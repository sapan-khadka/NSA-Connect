import { cleanup, fireEvent, render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";

import type { MemberResponse } from "../lib/auth-api";
import { PrepTaskChecklist } from "./PrepTaskChecklist";
import { ChecklistTaskCard } from "./ChecklistTaskCard";
import { prepTaskToEventTask } from "../lib/task-adapters";
import type { PrepTaskResponse } from "../lib/events-api";

const assignableMembers: MemberResponse[] = [
  {
    id: 2,
    full_name: "Board Member",
    email: "board@semo.edu",
    student_id: "87654321",
    major: "Administration",
    graduation_year: 2028,
    role: "board",
    status: "approved",
    position: "member",
  },
];

const task: PrepTaskResponse = {
  id: 10,
  group_name: "Setup",
  due_date: "2030-06-10T12:00:00+00:00",
  assignee_id: null,
  is_overdue: true,
  is_complete: false,
  checklist_items: [
    { id: 1, label: "Reserve room", is_completed: false, sort_order: 0 },
    { id: 2, label: "Arrange chairs", is_completed: true, sort_order: 1 },
  ],
};

describe("PrepTaskChecklist", () => {
  afterEach(() => {
    cleanup();
  });

  it("renders checklist items, progress bar, and status badges", () => {
    render(
      <PrepTaskChecklist
        task={task}
        canToggle={false}
        canAssign={false}
        assignableMembers={assignableMembers}
        onToggleItem={vi.fn()}
        onAssign={vi.fn()}
      />,
    );

    expect(screen.getByText("Setup")).toBeInTheDocument();
    expect(screen.getByText("Overdue")).toBeInTheDocument();
    expect(screen.getByRole("article")).toHaveClass("border-primary/20");
    expect(screen.getByRole("progressbar", { name: "Task progress" })).toBeInTheDocument();
    expect(
      screen.getByRole("progressbar", { name: "Task progress" }).firstChild,
    ).toHaveClass("bg-overdue");
    expect(screen.getByText("Reserve room")).toBeInTheDocument();
  });

  it("does not show overdue styling for completed tasks past due date", () => {
    render(
      <PrepTaskChecklist
        task={{ ...task, is_overdue: true, is_complete: true }}
        canToggle={false}
        canAssign={false}
        assignableMembers={assignableMembers}
        onToggleItem={vi.fn()}
        onAssign={vi.fn()}
      />,
    );

    expect(screen.queryByText("Overdue")).not.toBeInTheDocument();
    expect(screen.getByRole("article")).toHaveClass("border-gray-200");
    expect(
      screen.getByRole("progressbar", { name: "Task progress" }).firstChild,
    ).toHaveClass("bg-foreground");
  });

  it("shows assignee dropdown for board members", async () => {
    const user = userEvent.setup();
    const onAssign = vi.fn();

    render(
      <PrepTaskChecklist
        task={task}
        canToggle={false}
        canAssign
        assignableMembers={assignableMembers}
        onToggleItem={vi.fn()}
        onAssign={onAssign}
      />,
    );

    await user.selectOptions(screen.getByLabelText("Assign checklist task"), "2");
    expect(onAssign).toHaveBeenCalledWith(10, 2);
  });

  it("toggles checklist items when allowed", async () => {
    const user = userEvent.setup();
    const onToggleItem = vi.fn();

    render(
      <PrepTaskChecklist
        task={task}
        canToggle
        canAssign={false}
        assignableMembers={assignableMembers}
        onToggleItem={onToggleItem}
        onAssign={vi.fn()}
      />,
    );

    await user.click(screen.getByRole("button", { name: "Check Reserve room" }));
    expect(onToggleItem).toHaveBeenCalledWith(10, 1, true);
  });
});


describe("Checklist deadline editing", () => {
  afterEach(() => {
    cleanup();
  });

  const normalizedTask = prepTaskToEventTask(task, {
    id: 1,
    name: "Demo event",
  });

  function renderDeadlineCard(
    overrides: Partial<
      React.ComponentProps<typeof ChecklistTaskCard>
    > = {},
  ) {
    const onSaveDeadline = vi.fn().mockResolvedValue(undefined);

    render(
      <ChecklistTaskCard
        task={normalizedTask}
        canToggle
        canAssign
        assignableMembers={assignableMembers}
        onToggleItem={vi.fn()}
        onAssign={vi.fn()}
        onSaveDeadline={onSaveDeadline}
        {...overrides}
      />,
    );

    return onSaveDeadline;
  }

  async function openEditor() {
    await userEvent.setup().click(
      screen.getByRole("button", { name: "Edit deadline" }),
    );

    return screen.getByLabelText(
      "Category deadline",
    ) as HTMLInputElement;
  }

  it("prefills the existing deadline in local time", async () => {
    renderDeadlineCard();

    const input = await openEditor();

    expect(input).toHaveAttribute("type", "datetime-local");

    expect(new Date(input.value).toISOString()).toBe(
      new Date(task.due_date).toISOString(),
    );
  });

  it("submits the updated deadline as an ISO timestamp", async () => {
    const onSaveDeadline = renderDeadlineCard();

    const input = await openEditor();
    const value = "2030-06-08T15:30";

    fireEvent.change(input, {
      target: { value },
    });

    await userEvent.setup().click(
      screen.getByRole("button", { name: "Save deadline" }),
    );

    expect(onSaveDeadline).toHaveBeenCalledTimes(1);

    expect(onSaveDeadline).toHaveBeenCalledWith(
      task.id,
      new Date(value).toISOString(),
    );

    await waitFor(() => {
      expect(
        screen.queryByLabelText("Category deadline"),
      ).not.toBeInTheDocument();
    });
  });

  it("cancels without saving and restores the original value", async () => {
    const onSaveDeadline = renderDeadlineCard();

    const input = await openEditor();
    const originalValue = input.value;

    fireEvent.change(input, {
      target: { value: "2030-06-08T15:30" },
    });

    await userEvent.setup().click(
      screen.getByRole("button", { name: "Cancel" }),
    );

    expect(onSaveDeadline).not.toHaveBeenCalled();

    const reopened = await openEditor();

    expect(reopened.value).toBe(originalValue);
  });

  it("disables saving when the deadline is empty", async () => {
    const onSaveDeadline = renderDeadlineCard();

    const input = await openEditor();

    fireEvent.change(input, {
      target: { value: "" },
    });

    expect(
      screen.getByRole("button", { name: "Save deadline" }),
    ).toBeDisabled();

    expect(onSaveDeadline).not.toHaveBeenCalled();
  });

  it("displays backend validation errors and keeps the editor open", async () => {
    const message = "Task due date must be before the event starts";

    const onSaveDeadline = vi.fn().mockRejectedValue({
      isAxiosError: true,
      response: {
        status: 400,
        data: { detail: message },
      },
    });

    renderDeadlineCard({ onSaveDeadline });

    const input = await openEditor();

    fireEvent.change(input, {
      target: { value: "2030-06-15T12:00" },
    });

    await userEvent.setup().click(
      screen.getByRole("button", { name: "Save deadline" }),
    );

    expect(await screen.findByRole("alert")).toHaveTextContent(
      message,
    );

    expect(input).toBeInTheDocument();
    expect(input.value).toBe("2030-06-15T12:00");
  });

  it("hides deadline editing from unauthorized members", () => {
    renderDeadlineCard({ canAssign: false });

    expect(
      screen.queryByRole("button", { name: "Edit deadline" }),
    ).not.toBeInTheDocument();
  });

  it("disables deadline editing during assignment", () => {
    renderDeadlineCard({ assigningTaskId: task.id });

    expect(
      screen.getByRole("button", { name: "Edit deadline" }),
    ).toBeDisabled();
  });

  it("disables deadline editing during a checklist item update", () => {
    renderDeadlineCard({
      togglingItemId: normalizedTask.checklist_items[0].id,
    });

    expect(
      screen.getByRole("button", { name: "Edit deadline" }),
    ).toBeDisabled();
  });

  it("prevents checklist toggles while editing a deadline", async () => {
    renderDeadlineCard();

    await openEditor();

    expect(
      screen.getByRole("button", { name: "Check Reserve room" }),
    ).toBeDisabled();

    expect(
      screen.queryByLabelText("Assign checklist task"),
    ).not.toBeInTheDocument();
  });
});
