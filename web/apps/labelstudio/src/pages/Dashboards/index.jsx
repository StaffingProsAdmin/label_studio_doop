/**
 * Dashboards Page Configuration
 */

import { SidebarMenu } from "../../components/SidebarMenu/SidebarMenu";
import { AdminDashboard as AdminDashboardComponent } from "./AdminDashboard";
import { ProjectManagerDashboard as ProjectManagerDashboardComponent } from "./ProjectManagerDashboard";
import { TeamLeadDashboard as TeamLeadDashboardComponent } from "./TeamLeadDashboard";
import { AnnotatorDashboard as AnnotatorDashboardComponent } from "./AnnotatorDashboard";

const MenuLayout = ({ children, ...routeProps }) => {
  const menuItems = [
    AdminDashboardPage,
    ProjectManagerDashboardPage,
    TeamLeadDashboardPage,
    AnnotatorDashboardPage
  ];
  return <SidebarMenu menuItems={menuItems} path={routeProps.match.url} children={children} />;
};

export const AdminDashboardPage = {
  title: "Admin Dashboard",
  path: "/dashboard/admin",
  exact: true,
  layout: MenuLayout,
  component: AdminDashboardComponent,
};

export const ProjectManagerDashboardPage = {
  title: "Project Manager Dashboard",
  path: "/dashboard/project-manager",
  component: ProjectManagerDashboardComponent,
};

export const TeamLeadDashboardPage = {
  title: "Team Lead Dashboard",
  path: "/dashboard/team-lead",
  component: TeamLeadDashboardComponent,
};

export const AnnotatorDashboardPage = {
  title: "Annotator Dashboard",
  path: "/dashboard/annotator",
  component: AnnotatorDashboardComponent,
};

// Export AdminDashboardPage as default for main routing
export default AdminDashboardPage;