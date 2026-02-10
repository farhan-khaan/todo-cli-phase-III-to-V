/**
 * Create Task Form Component
 * Form for creating new tasks
 */

"use client";

import { createTask } from "@/actions/tasks";
import { useState, useTransition } from "react";
import { useRouter } from "next/navigation";

export default function CreateTaskForm() {
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [priority, setPriority] = useState<"low" | "medium" | "high">("medium");
  const [tags, setTags] = useState("");
  const [dueDate, setDueDate] = useState("");
  const [isPending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState(false);
  const router = useRouter();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setSuccess(false);

    startTransition(async () => {
      const tagArray = tags
        ? tags.split(",").map((t) => t.trim()).filter((t) => t)
        : undefined;

      const result = await createTask({
        title,
        description: description || undefined,
        priority,
        due_date: dueDate || undefined,
        tags: tagArray,
      });

      if (result.success) {
        // Reset form
        setTitle("");
        setDescription("");
        setPriority("medium");
        setTags("");
        setDueDate("");
        setSuccess(true);

        // Hide success message after 3 seconds
        setTimeout(() => setSuccess(false), 3000);

        router.refresh();
      } else {
        setError(result.error || "Failed to create task");
      }
    });
  };

  return (
    <div className="glass rounded-[2rem] p-8 border border-white/20 shadow-2xl">
      <h2 className="text-3xl font-black text-white mb-8 tracking-tight drop-shadow-md">
        Deploy New Directive
      </h2>

      {/* Message Notifications */}
      <div className="space-y-4 mb-8">
        {error && (
          <div className="p-4 bg-red-500/20 border border-red-500/30 text-white rounded-2xl backdrop-blur-md animate-shake">
            <p className="text-xs font-black uppercase tracking-widest mb-1 opacity-60">System Alert</p>
            <p className="text-sm font-medium">{error}</p>
          </div>
        )}

        {success && (
          <div className="p-4 bg-green-500/20 border border-green-500/30 text-white rounded-2xl backdrop-blur-md animate-bounce-subtle">
            <p className="text-xs font-black uppercase tracking-widest mb-1 opacity-60">Success</p>
            <p className="text-sm font-bold">✅ Mission initialized successfully!</p>
          </div>
        )}
      </div>

      <form onSubmit={handleSubmit} className="space-y-6">
        {/* Title Input */}
        <div className="group">
          <label
            htmlFor="title"
            className="block text-[10px] font-black uppercase tracking-[0.2em] text-white/50 mb-2 px-1 group-focus-within:text-white transition-colors"
          >
            Mission Title <span className="text-red-400">*</span>
          </label>
          <input
            type="text"
            id="title"
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            required
            maxLength={500}
            disabled={isPending}
            className="
              w-full px-5 py-4
              bg-white/5 border border-white/10 rounded-2xl
              text-white placeholder-white/20 font-medium
              focus:bg-white/10 focus:border-white/30 focus:outline-none focus:ring-4 focus:ring-white/5
              disabled:opacity-50 disabled:cursor-not-allowed
              transition-all duration-300
            "
            placeholder="What is the objective?"
          />
        </div>

        {/* Description Input */}
        <div className="group">
          <label
            htmlFor="description"
            className="block text-[10px] font-black uppercase tracking-[0.2em] text-white/50 mb-2 px-1 group-focus-within:text-white transition-colors"
          >
            Tactical Brief
          </label>
          <textarea
            id="description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            maxLength={5000}
            rows={3}
            disabled={isPending}
            className="
              w-full px-5 py-4
              bg-white/5 border border-white/10 rounded-2xl
              text-white placeholder-white/20 font-medium
              focus:bg-white/10 focus:border-white/30 focus:outline-none focus:ring-4 focus:ring-white/5
              disabled:opacity-50 disabled:cursor-not-allowed
              resize-none transition-all duration-300
            "
            placeholder="Additional intelligence..."
          />
        </div>

        {/* Priority & Tags Side-by-Side */}
        <div className="grid grid-cols-2 gap-4">
          <div className="group">
            <label className="block text-[10px] font-black uppercase tracking-[0.1em] text-white/50 mb-2 px-1">
              Priority
            </label>
            <select
              id="priority"
              value={priority}
              onChange={(e) => setPriority(e.target.value as any)}
              disabled={isPending}
              className="
                    w-full px-4 py-3
                    bg-white/5 border border-white/10 rounded-xl
                    text-white font-bold text-sm
                    focus:bg-white/10 focus:border-white/30 focus:outline-none
                    disabled:opacity-50 transition-all
                    appearance-none cursor-pointer
                    "
            >
              <option value="low" className="bg-gray-900">🟢 Low</option>
              <option value="medium" className="bg-gray-900">🟡 Medium</option>
              <option value="high" className="bg-gray-900">🔴 High</option>
            </select>
          </div>

          <div className="group">
            <label className="block text-[10px] font-black uppercase tracking-[0.1em] text-white/50 mb-2 px-1">
              Directives
            </label>
            <input
              type="text"
              id="tags"
              value={tags}
              onChange={(e) => setTags(e.target.value)}
              disabled={isPending}
              className="
                    w-full px-4 py-3
                    bg-white/5 border border-white/10 rounded-xl
                    text-white placeholder-white/20 font-bold text-sm
                    focus:bg-white/10 focus:border-white/30 focus:outline-none
                    disabled:opacity-50 transition-all
                    "
              placeholder="tag1, tag2..."
            />
          </div>
        </div>

        {/* Due Date Input */}
        <div className="group">
          <label
            htmlFor="due_date"
            className="block text-[10px] font-black uppercase tracking-[0.2em] text-white/50 mb-2 px-1 group-focus-within:text-white transition-colors"
          >
            Mission Deadline
          </label>
          <div className="space-y-2">
            <input
              type="date"
              id="due_date"
              value={dueDate}
              onChange={(e) => setDueDate(e.target.value)}
              disabled={isPending}
              min={new Date().toISOString().split('T')[0]}
              className="
                w-full px-5 py-4
                bg-white/5 border border-white/10 rounded-2xl
                text-white font-medium
                focus:bg-white/10 focus:border-white/30 focus:outline-none focus:ring-4 focus:ring-white/5
                disabled:opacity-50 disabled:cursor-not-allowed
                transition-all duration-300
              "
            />
            {/* Quick Date Presets */}
            <div className="flex gap-2 flex-wrap">
              <button
                type="button"
                onClick={() => setDueDate(new Date().toISOString().split('T')[0])}
                disabled={isPending}
                className="px-3 py-1.5 bg-white/5 hover:bg-white/10 text-white/70 hover:text-white text-xs font-bold rounded-lg
                         border border-white/10 transition-all disabled:opacity-50"
              >
                Today
              </button>
              <button
                type="button"
                onClick={() => {
                  const tomorrow = new Date();
                  tomorrow.setDate(tomorrow.getDate() + 1);
                  setDueDate(tomorrow.toISOString().split('T')[0]);
                }}
                disabled={isPending}
                className="px-3 py-1.5 bg-white/5 hover:bg-white/10 text-white/70 hover:text-white text-xs font-bold rounded-lg
                         border border-white/10 transition-all disabled:opacity-50"
              >
                Tomorrow
              </button>
              <button
                type="button"
                onClick={() => {
                  const nextWeek = new Date();
                  nextWeek.setDate(nextWeek.getDate() + 7);
                  setDueDate(nextWeek.toISOString().split('T')[0]);
                }}
                disabled={isPending}
                className="px-3 py-1.5 bg-white/5 hover:bg-white/10 text-white/70 hover:text-white text-xs font-bold rounded-lg
                         border border-white/10 transition-all disabled:opacity-50"
              >
                Next Week
              </button>
              {dueDate && (
                <button
                  type="button"
                  onClick={() => setDueDate("")}
                  disabled={isPending}
                  className="px-3 py-1.5 bg-red-500/20 hover:bg-red-500/30 text-red-400 text-xs font-bold rounded-lg
                           border border-red-500/30 transition-all disabled:opacity-50"
                >
                  ✕ Clear
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Submit Button */}
        <button
          type="submit"
          disabled={isPending || !title.trim()}
          className="
            w-full py-5 px-6 mt-4
            bg-gradient-to-r from-blue-600 to-indigo-600
            text-white font-black uppercase tracking-[0.2em] text-xs rounded-2xl
            hover:from-blue-500 hover:to-indigo-500
            hover:shadow-2xl hover:shadow-blue-500/20
            disabled:opacity-50 disabled:cursor-not-allowed
            transition-all duration-300 transform active:scale-[0.98]
            flex items-center justify-center gap-3
          "
        >
          {isPending ? (
            <>
              <svg className="animate-spin h-4 w-4 text-white" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4" fill="none" />
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z" />
              </svg>
              Processing...
            </>
          ) : (
            <>Deploy Mission</>
          )}
        </button>
      </form>
    </div>
  );
}
