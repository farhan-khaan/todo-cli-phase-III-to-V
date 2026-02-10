/**
 * Task API Client for Next.js
 * Complete TypeScript client for your FastAPI backend
 */

const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class TaskAPI {
  private baseURL: string;
  private token: string | null;

  constructor(token?: string) {
    this.baseURL = `${API_URL}/api/v1`;
    this.token = token || null;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const headers = new Headers(options.headers);
    if (!headers.has("Content-Type")) {
      headers.set("Content-Type", "application/json");
    }

    if (this.token) {
      headers.set("Authorization", `Bearer ${this.token}`);
    }

    const url = `${this.baseURL}${endpoint}`;
    console.log(`[API] ${options.method || 'GET'} ${url}`);

    const response = await fetch(url, {
      ...options,
      headers,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({
        detail: "Unknown error",
      }));
      throw new APIError(
        error.detail || `HTTP ${response.status}`,
        response.status,
        error
      );
    }

    // Handle 204 No Content
    if (response.status === 204) {
      return undefined as T;
    }

    return response.json();
  }

  /**
   * Create a new task
   */
  async createTask(data: TaskCreate): Promise<Task> {
    return this.request<Task>("/tasks", {
      method: "POST",
      body: JSON.stringify(data),
    });
  }

  /**
   * Get all tasks for the authenticated user
   */
  async getTasks(): Promise<Task[]> {
    return this.request<Task[]>("/tasks");
  }

  /**
   * Get a specific task by ID
   */
  async getTask(id: string): Promise<Task> {
    return this.request<Task>(`/tasks/${id}`);
  }

  /**
   * Update a task (partial update)
   */
  async updateTask(id: string, data: TaskUpdate): Promise<Task> {
    return this.request<Task>(`/tasks/${id}`, {
      method: "PATCH",
      body: JSON.stringify(data),
    });
  }

  /**
   * Delete a task
   */
  async deleteTask(id: string): Promise<void> {
    return this.request<void>(`/tasks/${id}`, {
      method: "DELETE",
    });
  }

  /**
   * Toggle task completion status
   */
  async toggleComplete(id: string, completed: boolean): Promise<Task> {
    return this.updateTask(id, { completed });
  }

  /**
   * Check API health
   */
  async healthCheck(): Promise<HealthResponse> {
    return this.request<HealthResponse>("/health");
  }
}

// ============================================================================
// Type Definitions
// ============================================================================

export interface Task {
  id: string;
  user_id: string;
  title: string;
  description: string | null;
  completed: boolean;
  priority: Priority;
  due_date: string | null;
  tags: string[];
  created_at: string;
  updated_at: string;
  completed_at: string | null;
}

export interface TaskCreate {
  title: string;
  description?: string;
  priority?: Priority;
  due_date?: string;
  tags?: string[];
}

export interface TaskUpdate {
  title?: string;
  description?: string;
  completed?: boolean;
  priority?: Priority;
  due_date?: string;
  tags?: string[];
}

export type Priority = "low" | "medium" | "high";

export interface HealthResponse {
  status: string;
  environment: string;
  database?: string;
  timestamp: string;
}

// ============================================================================
// Custom Error Class
// ============================================================================

export class APIError extends Error {
  constructor(
    message: string,
    public status: number,
    public details?: any
  ) {
    super(message);
    this.name = "APIError";
  }

  isValidationError(): boolean {
    return this.status === 422;
  }

  isUnauthorized(): boolean {
    return this.status === 401;
  }

  isForbidden(): boolean {
    return this.status === 403;
  }

  isNotFound(): boolean {
    return this.status === 404;
  }
}

// ============================================================================
// Helper Functions
// ============================================================================

/**
 * Format date for display
 */
export function formatDate(dateString: string | null): string {
  if (!dateString) return "";
  const date = new Date(dateString);
  return date.toLocaleDateString();
}

/**
 * Format "time ago" style
 */
export function formatTimeAgo(dateString: string): string {
  const date = new Date(dateString);
  const now = new Date();
  const seconds = Math.floor((now.getTime() - date.getTime()) / 1000);

  if (seconds < 60) return "just now";
  if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
  if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
  if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`;
  return formatDate(dateString);
}

/**
 * Format due date for display
 */
export function formatDueDate(dateString: string | null): string {
  if (!dateString) return "";
  const date = new Date(dateString);
  const now = new Date();
  const today = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const dueDate = new Date(date.getFullYear(), date.getMonth(), date.getDate());

  const diffTime = dueDate.getTime() - today.getTime();
  const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));

  if (diffDays === 0) return "Today";
  if (diffDays === 1) return "Tomorrow";
  if (diffDays === -1) return "Yesterday";
  if (diffDays < -1) return `${Math.abs(diffDays)} days overdue`;
  if (diffDays < 7) return `In ${diffDays} days`;

  return date.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
}

/**
 * Check if task is overdue
 */
export function isTaskOverdue(task: Task): boolean {
  if (!task.due_date || task.completed) return false;
  const now = new Date();
  const dueDate = new Date(task.due_date);
  return dueDate < now;
}

/**
 * Get due date status color
 */
export function getDueDateColor(task: Task): string {
  if (!task.due_date || task.completed) return "text-white/40";

  const now = new Date();
  const dueDate = new Date(task.due_date);
  const diffDays = Math.ceil((dueDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24));

  if (diffDays < 0) return "text-red-400"; // Overdue
  if (diffDays === 0) return "text-orange-400"; // Due today
  if (diffDays <= 3) return "text-yellow-400"; // Due soon
  return "text-green-400"; // Future
}

/**
 * Get priority color classes (Tailwind)
 */
export function getPriorityColor(priority: Priority): string {
  const colors = {
    low: "text-green-600 bg-green-50 border-green-200",
    medium: "text-yellow-600 bg-yellow-50 border-yellow-200",
    high: "text-red-600 bg-red-50 border-red-200",
  };
  return colors[priority];
}

/**
 * Sort tasks
 */
export function sortTasks(
  tasks: Task[],
  sortBy: "created" | "priority" | "title" | "due_date" = "created",
  order: "asc" | "desc" = "desc"
): Task[] {
  const sorted = [...tasks];

  switch (sortBy) {
    case "created":
      sorted.sort(
        (a, b) =>
          new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
      );
      break;
    case "due_date":
      sorted.sort((a, b) => {
        // Tasks without due dates go to the end
        if (!a.due_date && !b.due_date) return 0;
        if (!a.due_date) return 1;
        if (!b.due_date) return -1;
        return new Date(a.due_date).getTime() - new Date(b.due_date).getTime();
      });
      break;
    case "priority":
      const priorityOrder = { high: 0, medium: 1, low: 2 };
      sorted.sort(
        (a, b) => priorityOrder[a.priority] - priorityOrder[b.priority]
      );
      break;
    case "title":
      sorted.sort((a, b) => a.title.localeCompare(b.title));
      break;
  }

  return order === "desc" ? sorted.reverse() : sorted;
}

/**
 * Filter tasks
 */
export function filterTasks(
  tasks: Task[],
  filter: {
    completed?: boolean;
    priority?: Priority;
    search?: string;
  }
): Task[] {
  return tasks.filter((task) => {
    if (filter.completed !== undefined && task.completed !== filter.completed) {
      return false;
    }
    if (filter.priority && task.priority !== filter.priority) {
      return false;
    }
    if (filter.search) {
      const search = filter.search.toLowerCase();
      const matchesTitle = task.title.toLowerCase().includes(search);
      const matchesDesc =
        task.description?.toLowerCase().includes(search) || false;
      if (!matchesTitle && !matchesDesc) {
        return false;
      }
    }
    return true;
  });
}
