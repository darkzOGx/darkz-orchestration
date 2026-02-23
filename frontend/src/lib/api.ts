const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface ChatResponse {
  conversation_id: string;
  response: string;
  routed_to: string | null;
  agent: string | null;
  model: string | null;
  usage: Record<string, number> | null;
}

export interface AgentInfo {
  role: string;
  name: string;
  department: string;
  tasks: string[];
}

export interface DepartmentInfo {
  name: string;
  department: string;
  agents: string[];
}

export async function sendMessage(message: string, conversationId?: string): Promise<ChatResponse> {
  const res = await fetch(`${API_URL}/api/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, conversation_id: conversationId }),
  });
  return res.json();
}

export async function getAgents(): Promise<AgentInfo[]> {
  const res = await fetch(`${API_URL}/api/agents`);
  return res.json();
}

export async function getDepartments(): Promise<DepartmentInfo[]> {
  const res = await fetch(`${API_URL}/api/departments`);
  return res.json();
}
