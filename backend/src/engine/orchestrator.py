import uuid
from pathlib import Path

from src.engine.agent_runtime import AgentRuntime
from src.engine.llm import LLMProvider, LLMResponse
from src.engine.loader import AgentLoader, LoadedAgent
from src.engine.router import OrchestratorRouter, RoutingResult
from src.engine.schemas import OrchestratorConfig, RoutingRule
from src.messaging.bus import MessageBus
from src.messaging.schemas import AgentMessage, MessageType, Priority


class OrchestrationEngine:
    def __init__(
        self,
        definitions_dir: str,
        llm: LLMProvider,
        message_bus: MessageBus | None = None,
    ):
        self.llm = llm
        self.message_bus = message_bus
        self.loader = AgentLoader(Path(definitions_dir))

        # Load all definitions
        self.loaded_agents = self.loader.load_all_agents()
        self.orchestrator_configs = self.loader.load_all_orchestrators()
        self.master_config = self.loader.load_master_orchestrator()

        # Build agent runtimes indexed by role
        self.agents: dict[str, AgentRuntime] = {}
        for loaded in self.loaded_agents:
            runtime = AgentRuntime(
                soul=loaded.soul,
                config=loaded.config,
                llm=self.llm,
            )
            self.agents[loaded.config.role] = runtime

        # Build department routers
        self.department_routers: dict[str, OrchestratorRouter] = {}
        self.department_agents: dict[str, list[str]] = {}
        for orch_config in self.orchestrator_configs:
            dept_name = self._normalize_department(orch_config.department)
            self.department_routers[dept_name] = OrchestratorRouter(
                routing_rules=orch_config.routing_rules
            )
            self.department_agents[dept_name] = orch_config.agents

        # Build master router
        if self.master_config and "routing_rules" in self.master_config:
            master_rules = [
                RoutingRule(**rule) for rule in self.master_config["routing_rules"]
            ]
            self.master_router = OrchestratorRouter(routing_rules=master_rules)
        else:
            self.master_router = OrchestratorRouter(routing_rules=[])

    def _normalize_department(self, name: str) -> str:
        return name.lower().replace(" & ", "_").replace(" ", "_")

    async def process_message(
        self, user_message: str, conversation_id: str | None = None
    ) -> dict:
        conversation_id = conversation_id or str(uuid.uuid4())

        # Step 1: Master orchestrator routes to department
        dept_result = self.master_router.route(user_message)
        if not dept_result:
            return {
                "conversation_id": conversation_id,
                "response": "I'm not sure which department can help with that. Could you clarify your request?",
                "routed_to": None,
                "agent": None,
            }

        department = dept_result.target

        # Step 2: Department orchestrator routes to agent
        dept_router = self.department_routers.get(department)
        agent_result = None
        if dept_router:
            agent_result = dept_router.route(user_message)

        if not agent_result:
            return {
                "conversation_id": conversation_id,
                "response": f"Routed to {department} department, but no specific agent matched. Please provide more details.",
                "routed_to": department,
                "agent": None,
            }

        # Step 3: Agent processes the message
        agent_role = agent_result.target
        agent_runtime = self.agents.get(agent_role)
        if not agent_runtime:
            return {
                "conversation_id": conversation_id,
                "response": f"Agent '{agent_role}' is not available.",
                "routed_to": department,
                "agent": agent_role,
            }

        response = await agent_runtime.process(user_message)

        # Publish to message bus if available
        if self.message_bus:
            msg = AgentMessage(
                id=str(uuid.uuid4()),
                from_agent=agent_role,
                to_agent="user",
                message_type=MessageType.RESPONSE,
                priority=Priority.P2,
                content=response.content,
                thread_id=conversation_id,
            )
            await self.message_bus.publish(f"agent:{agent_role}", msg)

        return {
            "conversation_id": conversation_id,
            "response": response.content,
            "routed_to": department,
            "agent": agent_role,
            "model": response.model,
            "usage": response.usage,
        }

    def list_agents(self) -> list[dict]:
        return [
            {
                "role": loaded.config.role,
                "name": loaded.soul.name,
                "department": loaded.department,
                "tasks": list(loaded.config.tasks.keys()),
            }
            for loaded in self.loaded_agents
        ]

    def list_departments(self) -> list[dict]:
        return [
            {
                "name": config.name,
                "department": config.department,
                "agents": config.agents,
            }
            for config in self.orchestrator_configs
        ]
