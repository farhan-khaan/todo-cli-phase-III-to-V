/**
 * Tasks Page - Enhanced with filtering, sorting, and search
 * Server Component that fetches tasks and delegates client-side filtering
 */

import { getTasks } from "@/actions/tasks";
import { Task } from "@/lib/api";
import Link from "next/link";
import TasksPageClient from "./TasksPageClient";

export const dynamic = "force-dynamic";

export default async function TasksPage() {
  let tasks: Task[] = [];
  let error: string | null = null;

  try {
    tasks = await getTasks();
  } catch (e) {
    error = e instanceof Error ? e.message : "Failed to load tasks";
    console.error("Error loading tasks:", e);
  }

  return (
    <div className="min-h-screen p-4 md:p-8 flex items-center justify-center">
      <div className="w-full max-w-7xl">
        {/* Header */}
        <header className="mb-8 flex flex-col md:flex-row justify-between items-center gap-4">
          <div className="flex items-center space-x-4">
            <Link href="/" className="text-white hover:opacity-80 transition-opacity">
              <span className="text-2xl font-bold bg-white/20 px-3 py-1 rounded-xl backdrop-blur-sm shadow-lg border border-white/20">←</span>
            </Link>
            <div>
              <h1 className="text-4xl font-extrabold text-white tracking-tight drop-shadow-lg">
                Task Dashboard
              </h1>
              <p className="text-indigo-100 text-sm font-medium tracking-wide drop-shadow-sm">
                Efficiency at your fingertips
              </p>
            </div>
          </div>

          <div className="flex items-center space-x-3">
            <Link
              href="/chat"
              className="glass px-6 py-2.5 rounded-full text-white font-bold text-sm
                       hover:bg-indigo-500/30 hover:backdrop-blur-xl transition-all duration-300
                       border border-white/20 flex items-center shadow-lg"
            >
              💬 Chat Assistant
            </Link>
          </div>
        </header>

        {/* Error Display */}
        {error && (
          <div className="mb-8 p-6 bg-red-500/20 backdrop-blur-md border border-red-500/30 rounded-2xl shadow-xl text-white">
            <div className="flex items-center gap-3 mb-4">
              <span className="text-2xl">⚠️</span>
              <h3 className="text-xl font-bold">Error Synchronizing Tasks</h3>
            </div>
            <p className="text-red-100 font-medium mb-3">{error}</p>
            <div className="text-sm text-red-200/80 bg-red-900/20 p-4 rounded-xl">
              Please verify your backend connection and environment variables.
            </div>
          </div>
        )}

        {/* Client-side component handles filtering/sorting */}
        <TasksPageClient tasks={tasks} />

        <footer className="mt-12 text-center">
          <p className="text-white/40 text-xs font-medium tracking-widest uppercase">
            System Orchestrator v2.0 • Premium Task Management
          </p>
        </footer>
      </div>
    </div>
  );
}
