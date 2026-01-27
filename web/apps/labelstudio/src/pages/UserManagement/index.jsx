/**
 * User Management Page Configuration
 */

import { SidebarMenu } from "../../components/SidebarMenu/SidebarMenu";
import { UserList as UserListComponent } from "./UserList";
import { CreateUserForm as CreateUserFormComponent } from "./CreateUserForm";
import { BulkUpload as BulkUploadComponent } from "./BulkUpload";

const MenuLayout = ({ children, ...routeProps }) => {
  const menuItems = [
    UserListPage,
    CreateUserFormPage,
    BulkUploadPage
  ];
  return <SidebarMenu menuItems={menuItems} path={routeProps.match.url} children={children} />;
};

export const UserListPage = {
  title: "User Management",
  path: "/users",
  exact: true,
  layout: MenuLayout,
  component: UserListComponent,
};

export const CreateUserFormPage = {
  title: "Create User",
  path: "/users/create",
  component: CreateUserFormComponent,
};

export const BulkUploadPage = {
  title: "Bulk Upload",
  path: "/users/bulk-upload",
  component: BulkUploadComponent,
};

// Export UserListPage as default for main routing
export default UserListPage;