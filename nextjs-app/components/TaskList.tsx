/**
 * Enhanced Task List Component with Inline Editing
 * Displays all tasks with interactive features including inline editing
 */

"use client";

import { Task, formatTimeAgo, formatDueDate, getDueDateColor, isTaskOverdue } from "@/lib/api";
import { updateTask, deleteTask } from "@/actions/tasks";
import { useState, useTransition } from "react";
import { Priority } from "@/lib/api";

interface TaskListProps {
  tasks: Task[];
}

export default function TaskList({ tasks }: TaskListProps) {
  const [loadingId, setLoadingId] = useState<string | null>(null);
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editForm, setEditForm] = useState<{
    title: string;
    description: string;
    priority: Priority;
    due_date: string;
    tags: string;
  }>({
    title: "",
    description: "",
    priority: "medium",
    due_date: "",
    tags: "",
  });
  const [isPending, startTransition] = useTransition();

  const handleToggle = async (task: Task) => {
    setLoadingId(task.id);
    startTransition(async () => {
      const result = await updateTask(task.id, {
        completed: !task.completed,
      });
      if (!result.success) {
        alert(`Error: ${result.error}`);
      }
      setLoadingId(null);
    });
  };

  const handleDelete = async (taskId: string) => {
    if (!confirm("Are you sure you want to delete this task?")) return;

    setLoadingId(taskId);
    startTransition(async () => {
      const result = await deleteTask(taskId);
      if (!result.success) {
        alert(`Error: ${result.error}`);
      }
      setLoadingId(null);
    });
  };

  const handleStartEdit = (task: Task) => {
    setEditingId(task.id);
    setEditForm({
      title: task.title,
      description: task.description || "",
      priority: task.priority,
      due_date: task.due_date || "",
      tags: task.tags.join(", "),
    });
  };

  const handleCancelEdit = () => {
    setEditingId(null);
  };

  const handleSaveEdit = async (taskId: string) => {
    setLoadingId(taskId);
    startTransition(async () => {
      const tagArray = editForm.tags
        ? editForm.tags.split(",").map((t) => t.trim()).filter((t) => t)
        : [];

      const result = await updateTask(taskId, {
        title: editForm.title,
        description: editForm.description || undefined,
        priority: editForm.priority,
        due_date: editForm.due_date || undefined,
        tags: tagArray.length > 0 ? tagArray : undefined,
      });

      if (result.success) {
        setEditingId(null);
      } else {
        alert(`Error: ${result.error}`);
      }
      setLoadingId(null);
    });
  };

  if (tasks.length === 0) {
    return (
      <div className="text-center py-24 bg-white/5 rounded-[1.5rem] border-2 border-dashed border-white/20">
        <div className="text-7xl mb-6 opacity-40">📋</div>
        <h3 className="text-2xl font-bold text-white mb-2">
          Workspace is Clear
        </h3>
        <p className="text-indigo-100/60 font-medium">
          Deploy your first directive to start tracking progress.
        </p>
      </div>
    );
  }

  return (
    <ul className="space-y-4 p-4 max-h-[70vh] overflow-y-auto custom-scrollbar">
      {tasks.map((task) => {
        const isEditing = editingId === task.id;
        const isLoading = loadingId === task.id;

        return (
          <li
            key={task.id}
            className={`
              group relative
              flex flex-col gap-4 p-6
              bg-white/10 backdrop-blur-md rounded-[1.5rem]
              border border-white/10 transition-all duration-300
              hover:bg-white/20 hover:border-white/30 hover:scale-[1.01] hover:shadow-2xl
              ${task.completed ? "opacity-50" : ""}
              ${isTaskOverdue(task) && !task.completed ? "ring-2 ring-red-400/30" : ""}
            `}
          >
            {isEditing ? (
              /* EDIT MODE */
              <div className="space-y-4 animate-in fade-in duration-300">
                {/* Title Input */}
                <input
                  type="text"
                  value={editForm.title}
                  onChange={(e) => setEditForm({ ...editForm, title: e.target.value })}
                  className="w-full px-4 py-3 bg-white/5 border border-white/20 rounded-xl
                           text-white font-bold text-lg
                           focus:bg-white/10 focus:border-white/40 focus:outline-none focus:ring-2 focus:ring-white/10
                           transition-all"
                  placeholder="Task title..."
                />

                {/* Description Textarea */}
                <textarea
                  value={editForm.description}
                  onChange={(e) => setEditForm({ ...editForm, description: e.target.value })}
                  rows={3}
                  className="w-full px-4 py-3 bg-white/5 border border-white/20 rounded-xl
                           text-white text-sm
                           focus:bg-white/10 focus:border-white/40 focus:outline-none focus:ring-2 focus:ring-white/10
                           resize-none transition-all"
                  placeholder="Description..."
                />

                {/* Priority & Due Date Grid */}
                <div className="grid grid-cols-2 gap-3">
                  <select
                    value={editForm.priority}
                    onChange={(e) => setEditForm({ ...editForm, priority: e.target.value as Priority })}
                    className="px-4 py-2 bg-white/5 border border-white/20 rounded-lg
                             text-white font-bold text-sm
                             focus:bg-white/10 focus:border-white/40 focus:outline-none
                             transition-all appearance-none cursor-pointer"
                  >
                    <option value="low" className="bg-gray-900">🟢 Low</option>
                    <option value="medium" className="bg-gray-900">🟡 Medium</option>
                    <option value="high" className="bg-gray-900">🔴 High</option>
                  </select>

                  <input
                    type="date"
                    value={editForm.due_date}
                    onChange={(e) => setEditForm({ ...editForm, due_date: e.target.value })}
                    className="px-4 py-2 bg-white/5 border border-white/20 rounded-lg
                             text-white font-bold text-sm  
                             focus:bg-white/10 focus:border-white/40 focus:outline-none
                             transition-all"
                  />
                </div>

                {/* Tags Input */}
                <input
                  type="text"
                  value={editForm.tags}
                  onChange={(e) => setEditForm({ ...editForm, tags: e.target.value })}
                  className="w-full px-4 py-2 bg-white/5 border border-white/20 rounded-lg
                           text-white text-sm
                           focus:bg-white/10 focus:border-white/40 focus:outline-none focus:ring-2 focus:ring-white/10
                           transition-all"
                  placeholder="tag1, tag2, tag3..."
                />

                {/* Action Buttons */}
                <div className="flex gap-2">
                  <button
                    onClick={() => handleSaveEdit(task.id)}
                    disabled={isLoading || !editForm.title.trim()}
                    className="flex-1 px-4 py-3 bg-gradient-to-r from-green-500 to-emerald-500
                             text-white font-bold text-sm rounded-xl
                             hover:from-green-600 hover:to-emerald-600
                             disabled:opacity-50 disabled:cursor-not-allowed
                             transition-all duration-300 shadow-lg"
                  >
                    {isLoading ? "Saving..." : "✓ Save Changes"}
                  </button>
                  <button
                    onClick={handleCancelEdit}
                    disabled={isLoading}
                    className="px-4 py-3 bg-white/10 hover:bg-white/20 text-white font-bold text-sm rounded-xl
                             border border-white/20
                             disabled:opacity-50 disabled:cursor-not-allowed
                             transition-all duration-300"
                  >
                    ✕ Cancel
                  </button>
                </div>
              </div>
            ) : (
              /* DISPLAY MODE */
              <div className="flex items-start gap-5">
                {/* Checkbox */}
                <div className="flex-shrink-0 pt-1">
                  <div
                    className={`
                      w-6 h-6 rounded-lg border-2 flex items-center justify-center transition-all duration-300 cursor-pointer
                      ${task.completed ? 'bg-green-500 border-green-500 shadow-lg shadow-green-500/30' : 'border-white/30 hover:border-white/60'}
                    `}
                    onClick={() => !isPending && handleToggle(task)}
                  >
                    {task.completed && (
                      <svg className="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={3} d="M5 13l4 4L19 7" />
                      </svg>
                    )}
                  </div>
                </div>

                {/* Task Content */}
                <div className="flex-1 min-w-0">
                  {/* Header */}
                  <div className="flex items-center justify-between mb-2 flex-wrap gap-2">
                    <div className="flex items-center space-x-2">
                      <span
                        className={`
                          inline-flex items-center px-3 py-1 
                          rounded-full text-[10px] font-black uppercase tracking-widest border
                          ${task.priority === 'high' ? 'bg-red-500/20 text-red-400 border-red-500/30' :
                            task.priority === 'medium' ? 'bg-yellow-500/20 text-yellow-400 border-yellow-500/30' :
                              'bg-green-500/20 text-green-400 border-green-500/30'}
                        `}
                      >
                        {task.priority}
                      </span>
                      {task.due_date && (
                        <span className={`text-[10px] font-bold tracking-wider ${getDueDateColor(task)}`}>
                          ⏰ {formatDueDate(task.due_date)}
                        </span>
                      )}
                    </div>
                    <span className="text-[10px] font-bold text-white/40 tracking-wider">
                      {formatTimeAgo(task.created_at)}
                    </span>
                  </div>

                  {/* Title */}
                  <h3
                    className={`
                      text-xl font-bold mb-2 tracking-tight transition-all duration-300
                      ${task.completed ? "line-through text-white/30" : "text-white"}
                    `}
                  >
                    {task.title}
                  </h3>

                  {/* Description */}
                  {task.description && (
                    <p
                      className={`
                        text-sm mb-4 leading-relaxed font-medium
                        ${task.completed ? "text-white/20" : "text-white/70"}
                      `}
                    >
                      {task.description}
                    </p>
                  )}

                  {/* Tags */}
                  {task.tags.length > 0 && (
                    <div className="flex flex-wrap items-center gap-2">
                      {task.tags.map((tag) => (
                        <span
                          key={tag}
                          className="inline-flex items-center px-3 py-1 
                                   rounded-full text-[10px] font-bold
                                   bg-white/5 text-white/80 border border-white/10 hover:bg-white/10 transition-colors"
                        >
                          #{tag}
                        </span>
                      ))}
                    </div>
                  )}
                </div>

                {/* Action Buttons */}
                <div className="flex flex-col space-y-2 opacity-0 group-hover:opacity-100 transition-opacity duration-300">
                  <button
                    onClick={() => handleStartEdit(task)}
                    disabled={isPending}
                    className="p-3 rounded-xl bg-blue-500/20 text-blue-400 border border-blue-500/20
                             hover:bg-blue-500/40 hover:text-white transition-all active:scale-95
                             disabled:opacity-50 disabled:cursor-not-allowed"
                    aria-label="Edit task"
                  >
                    ✏️
                  </button>
                  <button
                    onClick={() => handleDelete(task.id)}
                    disabled={isLoading || isPending}
                    className="p-3 rounded-xl bg-red-500/20 text-red-400 border border-red-500/20
                             hover:bg-red-500/40 hover:text-white transition-all active:scale-95
                             disabled:opacity-50 disabled:cursor-not-allowed"
                    aria-label="Delete task"
                  >
                    {isLoading ? "..." : "🗑️"}
                  </button>
                </div>
              </div>
            )}
          </li>
        );
      })}
    </ul>
  );
}
