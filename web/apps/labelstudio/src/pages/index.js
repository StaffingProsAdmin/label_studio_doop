import { ProjectsPage } from "./Projects/Projects";
import { HomePage } from "./Home/HomePage";
import { OrganizationPage } from "./Organization";
import { ModelsPage } from "./Organization/Models/ModelsPage";
import { FF_HOMEPAGE, isFF } from "../utils/feature-flags";
import { pages } from "@humansignal/app-common";
import AdminDashboardPage from "./Dashboards";
import TaskQueuePage from "./Workflow";
import UserManagementPage from "./UserManagement";

export const Pages = [
  isFF(FF_HOMEPAGE) && HomePage,
  ProjectsPage,
  OrganizationPage,
  ModelsPage,
  pages.AccountSettingsPage,
  // RBAC Features
  AdminDashboardPage,
  TaskQueuePage,
  UserManagementPage,
].filter(Boolean);
