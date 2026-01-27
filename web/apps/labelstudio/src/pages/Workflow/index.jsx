/**
 * Workflow Page Configuration
 */

import { SidebarMenu } from "../../components/SidebarMenu/SidebarMenu";
import { TaskQueue as TaskQueueComponent } from "./TaskQueue";
import { ReviewQueue as ReviewQueueComponent } from "./ReviewQueue";

const MenuLayout = ({ children, ...routeProps }) => {
  const menuItems = [
    TaskQueuePage,
    ReviewQueuePage
  ];
  return <SidebarMenu menuItems={menuItems} path={routeProps.match.url} children={children} />;
};

export const TaskQueuePage = {
  title: "Task Queue",
  path: "/workflow/task-queue",
  exact: true,
  layout: MenuLayout,
  component: TaskQueueComponent,
};

export const ReviewQueuePage = {
  title: "Review Queue",
  path: "/workflow/review-queue",
  component: ReviewQueueComponent,
};

// Export TaskQueuePage as default for main routing
export default TaskQueuePage;