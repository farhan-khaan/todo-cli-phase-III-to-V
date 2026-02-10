/**
 * Tasks Page Client Component
 * Handles client-side filtering, sorting, and layout
 */

"use client";

import { Task, sortTasks, filterTasks } from "@/lib/api";
import TaskList from "@/components/TaskList";
import CreateTaskForm from "@/components/CreateTaskForm";
import TaskFilters, { SortOption, FilterStatus } from "@/components/TaskFilters";
import { useState, useMemo } from "react";
import { Priority } from "@/lib/api";

interface TasksPageClientProps {
    tasks: Task[];
}

export default function TasksPageClient({ tasks }: TasksPageClientProps) {
    const [filterStatus, setFilterStatus] = useState<FilterStatus>("all");
    const [filterPriority, setFilterPriority] = useState<Priority | "all">("all");
    const [searchQuery, setSearchQuery] = useState("");
    const [sortBy, setSortBy] = useState<SortOption>("created");
    const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

    // Apply filters and sorting
    const filteredAndSortedTasks = useMemo(() => {
        // First, filter
        let result = filterTasks(tasks, {
            completed: filterStatus === "all" ? undefined : filterStatus === "completed",
            priority: filterPriority === "all" ? undefined : filterPriority,
            search: searchQuery || undefined,
        });

        // Then, sort
        result = sortTasks(result, sortBy, sortOrder);

        return result;
    }, [tasks, filterStatus, filterPriority, searchQuery, sortBy, sortOrder]);

    const handleFilterChange = (filters: {
        status: FilterStatus;
        priority: Priority | "all";
        search: string;
    }) => {
        setFilterStatus(filters.status);
        setFilterPriority(filters.priority);
        setSearchQuery(filters.search);
    };

    const handleSortChange = (sort: SortOption, order: "asc" | "desc") => {
        setSortBy(sort);
        setSortOrder(order);
    };

    return (
        <main>
            {/* Stats Bar */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
                <div className="glass p-6 rounded-3xl shadow-xl border border-white/20">
                    <div className="text-white/60 text-xs font-bold uppercase tracking-widest mb-1">
                        Total Assets
                    </div>
                    <div className="text-4xl font-black text-white">{tasks.length}</div>
                </div>
                <div className="glass p-6 rounded-3xl shadow-xl border border-white/20">
                    <div className="text-white/60 text-xs font-bold uppercase tracking-widest mb-1">
                        Completed
                    </div>
                    <div className="text-4xl font-black text-green-400">
                        {tasks.filter((t) => t.completed).length}
                    </div>
                </div>
                <div className="glass p-6 rounded-3xl shadow-xl border border-white/20">
                    <div className="text-white/60 text-xs font-bold uppercase tracking-widest mb-1">
                        Pending
                    </div>
                    <div className="text-4xl font-black text-indigo-300">
                        {tasks.filter((t) => !t.completed).length}
                    </div>
                </div>
            </div>

            {/* Filters */}
            <TaskFilters
                onFilterChange={handleFilterChange}
                onSortChange={handleSortChange}
                totalTasks={tasks.length}
                filteredCount={filteredAndSortedTasks.length}
            />

            {/* Main Layout Grid */}
            <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
                {/* Create Form Container */}
                <div className="lg:col-span-4 sticky top-8">
                    <CreateTaskForm />
                </div>

                {/* Task List Container */}
                <div className="lg:col-span-8 flex flex-col space-y-4">
                    <div className="flex items-center justify-between px-2">
                        <div>
                            <h2 className="text-2xl font-black text-white drop-shadow-md">
                                Current Sprint
                            </h2>
                            <p className="text-indigo-100/70 text-sm font-medium">
                                {filteredAndSortedTasks.length === 0
                                    ? "No tasks match your filters..."
                                    : `Viewing ${filteredAndSortedTasks.length} task${filteredAndSortedTasks.length !== 1 ? "s" : ""}`}
                            </p>
                        </div>
                    </div>

                    <div className="glass rounded-[2rem] p-2 border border-white/20 shadow-2xl overflow-hidden">
                        <TaskList tasks={filteredAndSortedTasks} />
                    </div>
                </div>
            </div>
        </main>
    );
}
