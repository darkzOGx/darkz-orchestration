import type { AgentInfo } from "@/lib/api";

export function AgentCard({ agent }: { agent: AgentInfo }) {
  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-lg p-4 hover:border-zinc-700 transition-colors">
      <h3 className="font-semibold text-white">{agent.name}</h3>
      <p className="text-xs text-zinc-500 mt-1">{agent.department}</p>
      <p className="text-sm text-zinc-400 mt-1">{agent.role}</p>
      <div className="mt-3 flex flex-wrap gap-1">
        {agent.tasks.slice(0, 3).map((task) => (
          <span
            key={task}
            className="text-xs bg-zinc-800 text-zinc-400 px-2 py-0.5 rounded"
          >
            {task}
          </span>
        ))}
        {agent.tasks.length > 3 && (
          <span className="text-xs text-zinc-500">
            +{agent.tasks.length - 3} more
          </span>
        )}
      </div>
    </div>
  );
}
