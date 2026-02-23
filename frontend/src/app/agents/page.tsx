"use client";

import { useEffect, useState } from "react";
import { AgentCard } from "@/components/agent-card";
import { getAgents, type AgentInfo } from "@/lib/api";

export default function AgentsPage() {
  const [agents, setAgents] = useState<AgentInfo[]>([]);
  const [filter, setFilter] = useState("");

  useEffect(() => {
    getAgents().then(setAgents).catch(() => {});
  }, []);

  const departments = [...new Set(agents.map((a) => a.department))];
  const filtered = filter
    ? agents.filter((a) => a.department === filter)
    : agents;

  return (
    <div className="p-6 overflow-y-auto h-full">
      <h2 className="text-2xl font-bold mb-4">Agents ({agents.length})</h2>
      <div className="flex gap-2 mb-4 flex-wrap">
        <button
          onClick={() => setFilter("")}
          className={`px-3 py-1 rounded text-sm ${!filter ? "bg-blue-600 text-white" : "bg-zinc-800 text-zinc-400"}`}
        >
          All
        </button>
        {departments.map((dept) => (
          <button
            key={dept}
            onClick={() => setFilter(dept)}
            className={`px-3 py-1 rounded text-sm ${filter === dept ? "bg-blue-600 text-white" : "bg-zinc-800 text-zinc-400"}`}
          >
            {dept}
          </button>
        ))}
      </div>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filtered.map((agent) => (
          <AgentCard key={agent.role} agent={agent} />
        ))}
      </div>
    </div>
  );
}
