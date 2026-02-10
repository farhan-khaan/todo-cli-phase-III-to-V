/**
 * Task Filters Component
 * Premium filtering and sorting controls with glassmorphism design
 */

"use client";

import { Priority } from "@/lib/api";
import { useState } from "react";

export type SortOption = "created" | "priority" | "title" | "due_date";
export type FilterStatus = "all" | "active" | "completed";

interface TaskFiltersProps {
    onFilterChange: (filters: {
        status: FilterStatus;
        priority: Priority | "all";
        search: string;
    }) => void;
    onSortChange: (sort: SortOption, order: "asc" | "desc") => void;
    totalTasks: number;
    filteredCount: number;
}

export default function TaskFilters({
    onFilterChange,
    onSortChange,
    totalTasks,
    filteredCount,
}: TaskFiltersProps) {
    const [status, setStatus] = useState<FilterStatus>("all");
    const [priority, setPriority] = useState<Priority | "all">("all");
    const [search, setSearch] = useState("");
    const [sortBy, setSortBy] = useState<SortOption>("created");
    const [sortOrder, setSortOrder] = useState<"asc" | "desc">("desc");

    const handleFilterChange = (
        newStatus?: FilterStatus,
        newPriority?: Priority | "all",
        newSearch?: string
    ) => {
        const updatedStatus = newStatus ?? status;
        const updatedPriority = newPriority ?? priority;
        const updatedSearch = newSearch ?? search;

        setStatus(updatedStatus);
        setPriority(updatedPriority);
        setSearch(updatedSearch);

        onFilterChange({
            status: updatedStatus,
            priority: updatedPriority,
            search: updatedSearch,
        });
    };

    const handleSortChange = (
        newSortBy?: SortOption,
        newSortOrder?: "asc" | "desc"
    ) => {
        const updatedSortBy = newSortBy ?? sortBy;
        const updatedSortOrder = newSortOrder ?? sortOrder;

        setSortBy(updatedSortBy);
        setSortOrder(updatedSortOrder);

        onSortChange(updatedSortBy, updatedSortOrder);
    };

    const resetFilters = () => {
        setStatus("all");
        setPriority("all");
        setSearch("");
        setSortBy("created");
        setSortOrder("desc");

        onFilterChange({ status: "all", priority: "all", search: "" });
        onSortChange("created", "desc");
    };

    const hasActiveFilters =
        status !== "all" || priority !== "all" || search !== "";

    return (
        <div className="glass rounded-[2rem] p-6 border border-white/20 shadow-2xl mb-6">
            {/* Header */}
            <div className="flex items-center justify-between mb-6">
                <div>
                    <h3 className="text-xl font-black text-white tracking-tight">
                        Filter & Sort
                    </h3>
                    <p className="text-xs text-white/60 font-medium mt-1">
                        Showing {filteredCount} of {totalTasks} tasks
                    </p>
                </div>
                {hasActiveFilters && (
                    <button
                        onClick={resetFilters}
                        className="px-4 py-2 bg-white/10 hover:bg-white/20 text-white text-xs font-bold rounded-xl
                     border border-white/20 transition-all duration-300 hover:scale-105"
                    >
                        ✕ Reset All
                    </button>
                )}
            </div>

            {/* Search Bar */}
            <div className="mb-4">
                <div className="relative">
                    <input
                        type="text"
                        value={search}
                        onChange={(e) => handleFilterChange(undefined, undefined, e.target.value)}
                        placeholder="Search tasks..."
                        className="w-full px-5 py-3 pl-12 bg-white/5 border border-white/10 rounded-xl
                     text-white placeholder-white/30 font-medium
                     focus:bg-white/10 focus:border-white/30 focus:outline-none focus:ring-4 focus:ring-white/5
                     transition-all duration-300"
                    />
                    <span className="absolute left-4 top-1/2 -translate-y-1/2 text-white/40 text-lg">
                        🔍
                    </span>
                </div>
            </div>

            {/* Filters Grid */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                {/* Status Filter */}
                <div>
                    <label className="block text-[10px] font-black uppercase tracking-widest text-white/50 mb-2 px-1">
                        Status
                    </label>
                    <div className="flex gap-2">
                        {(["all", "active", "completed"] as FilterStatus[]).map((s) => (
                            <button
                                key={s}
                                onClick={() => handleFilterChange(s)}
                                className={`flex-1 px-3 py-2 rounded-lg text-xs font-bold uppercase tracking-wider
                         border transition-all duration-300
                         ${status === s
                                        ? "bg-white/20 text-white border-white/40 shadow-lg"
                                        : "bg-white/5 text-white/60 border-white/10 hover:bg-white/10"
                                    }`}
                            >
                                {s}
                            </button>
                        ))}
                    </div>
                </div>

                {/* Priority Filter */}
                <div>
                    <label className="block text-[10px] font-black uppercase tracking-widest text-white/50 mb-2 px-1">
                        Priority
                    </label>
                    <select
                        value={priority}
                        onChange={(e) =>
                            handleFilterChange(undefined, e.target.value as Priority | "all")
                        }
                        className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg
                     text-white font-bold text-xs
                     focus:bg-white/10 focus:border-white/30 focus:outline-none
                     transition-all appearance-none cursor-pointer"
                    >
                        <option value="all" className="bg-gray-900">
                            All Priorities
                        </option>
                        <option value="high" className="bg-gray-900">
                            🔴 High
                        </option>
                        <option value="medium" className="bg-gray-900">
                            🟡 Medium
                        </option>
                        <option value="low" className="bg-gray-900">
                            🟢 Low
                        </option>
                    </select>
                </div>

                {/* Sort By */}
                <div>
                    <label className="block text-[10px] font-black uppercase tracking-widest text-white/50 mb-2 px-1">
                        Sort By
                    </label>
                    <select
                        value={sortBy}
                        onChange={(e) =>
                            handleSortChange(e.target.value as SortOption)
                        }
                        className="w-full px-4 py-2 bg-white/5 border border-white/10 rounded-lg
                     text-white font-bold text-xs
                     focus:bg-white/10 focus:border-white/30 focus:outline-none
                     transition-all appearance-none cursor-pointer"
                    >
                        <option value="created" className="bg-gray-900">
                            📅 Created Date
                        </option>
                        <option value="due_date" className="bg-gray-900">
                            ⏰ Due Date
                        </option>
                        <option value="priority" className="bg-gray-900">
                            ⭐ Priority
                        </option>
                        <option value="title" className="bg-gray-900">
                            🔤 Title
                        </option>
                    </select>
                </div>

                {/* Sort Order */}
                <div>
                    <label className="block text-[10px] font-black uppercase tracking-widest text-white/50 mb-2 px-1">
                        Order
                    </label>
                    <button
                        onClick={() =>
                            handleSortChange(undefined, sortOrder === "asc" ? "desc" : "asc")
                        }
                        className="w-full px-4 py-2 bg-white/10 hover:bg-white/20 text-white font-bold text-xs rounded-lg
                     border border-white/20 transition-all duration-300 flex items-center justify-center gap-2"
                    >
                        {sortOrder === "asc" ? "↑ Ascending" : "↓ Descending"}
                    </button>
                </div>
            </div>
        </div>
    );
}
