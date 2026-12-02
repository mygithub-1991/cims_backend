# Role-Based Access Control (RBAC) Design

**Date:** 2026-04-07  
**System:** Coaching Institute Management System (CIMS)

---

## 🎭 Roles Hierarchy

```
Super Admin (Full System Access)
    │
    ├── Admin (Institute Management)
    │   │
    │   ├── Teacher (Academic Operations)
    │   │
    │   └── Accountant (Financial Operations)
    │       │
    │       └── Reception (Data Entry & Queries)
    │
    ├── Student (View Own Data)
    │
    └── Parent (View Child's Data)
```

---

## 👥 Role Definitions

### 1. **SUPER_ADMIN**
- **Purpose:** System owner, full control
- **Access:** Everything
- **Can:**
  - Manage all admins
  - Access all institutes (if multi-tenant)
  - System configuration
  - View all audit logs

### 2. **ADMIN**
- **Purpose:** Institute owner/principal
- **Access:** Full institute management
- **Can:**
  - Manage teachers, students, batches
  - Manage fees and expenses
  - View all reports
  - Manage accountant and reception users
  - Cannot: Delete super admin or other admins

### 3. **TEACHER**
- **Purpose:** Teaching staff
- **Access:** Academic operations
- **Can:**
  - View assigned batches and students
  - Mark attendance for their batches
  - View student academic records
  - Cannot: Manage fees, expenses, or other teachers

### 4. **ACCOUNTANT**
- **Purpose:** Financial management
- **Access:** Financial operations
- **Can:**
  - Manage fees (collect, view records)
  - Manage expenses
  - Generate financial reports
  - Cannot: Manage teachers, batches, or attendance

### 5. **RECEPTION**
- **Purpose:** Front desk, data entry
- **Access:** Basic CRUD operations
- **Can:**
  - Add/edit students
  - View batches and schedules
  - View fee status
  - Cannot: Delete records, manage finances, or attendance

### 6. **STUDENT**
- **Purpose:** Self-service portal
- **Access:** Own data only
- **Can:**
  - View own attendance
  - View own fee records
  - View batch schedule
  - Download receipts
  - Cannot: See other students' data

### 7. **PARENT**
- **Purpose:** Monitor child's progress
- **Access:** Child's data only
- **Can:**
  - View child's attendance
  - View child's fee status
  - Pay fees (if online payment enabled)
  - Cannot: See other students' data

---

## 🔐 Permissions Matrix

| Feature | Super Admin | Admin | Teacher | Accountant | Reception | Student | Parent |
|---------|:-----------:|:-----:|:-------:|:----------:|:---------:|:-------:|:------:|
| **Users** |
| Create Users | ✅ | ✅ (not admin) | ❌ | ❌ | ❌ | ❌ | ❌ |
| Edit Users | ✅ | ✅ (not admin) | ❌ | ❌ | ❌ | ❌ | ❌ |
| Delete Users | ✅ | ✅ (not admin) | ❌ | ❌ | ❌ | ❌ | ❌ |
| View Users | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| **Teachers** |
| Create Teacher | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Edit Teacher | ✅ | ✅ | Own only | ❌ | ❌ | ❌ | ❌ |
| Delete Teacher | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| View Teachers | ✅ | ✅ | All | 📖 View | 📖 View | ❌ | ❌ |
| **Batches** |
| Create Batch | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Edit Batch | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Delete Batch | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| View Batches | ✅ | ✅ | Assigned | 📖 View | 📖 View | Own | Own |
| **Students** |
| Create Student | ✅ | ✅ | ❌ | ❌ | ✅ | ❌ | ❌ |
| Edit Student | ✅ | ✅ | ❌ | ❌ | ✅ | Own profile | ❌ |
| Delete Student | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| View Students | ✅ | ✅ | Batch students | 📖 All | 📖 All | Own | Child |
| **Attendance** |
| Mark Attendance | ✅ | ✅ | Own batches | ❌ | ❌ | ❌ | ❌ |
| Edit Attendance | ✅ | ✅ | Own batches | ❌ | ❌ | ❌ | ❌ |
| View Attendance | ✅ | ✅ | Own batches | 📖 All | 📖 All | Own | Child |
| Attendance Reports | ✅ | ✅ | Own batches | ❌ | ❌ | Own | Child |
| **Fees** |
| Collect Fee | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| Edit Fee | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| Delete Fee | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| View Fees | ✅ | ✅ | ❌ | ✅ | 📖 Status | Own | Child |
| Fee Reports | ✅ | ✅ | ❌ | ✅ | ❌ | Own | Child |
| **Expenses** |
| Create Expense | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| Edit Expense | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| Delete Expense | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| View Expenses | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| Expense Reports | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| **Reports** |
| Financial Reports | ✅ | ✅ | ❌ | ✅ | ❌ | ❌ | ❌ |
| Attendance Reports | ✅ | ✅ | Own batches | ❌ | ❌ | Own | Child |
| Student Reports | ✅ | ✅ | Batch students | ❌ | ❌ | Own | Child |
| **System** |
| Recovery (Deleted) | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| Audit Logs | ✅ | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ |
| System Settings | ✅ | ❌ | ❌ | ❌ | ❌ | ❌ | ❌ |

**Legend:**
- ✅ Full Access (Create, Read, Update, Delete)
- 📖 Read Only
- ❌ No Access
- "Own" = Only their own data
- "Child" = Only their child's data
- "Assigned" = Only assigned to them

---

## 🔑 Permission Constants

```python
# Backend permissions
class Permission:
    # Users
    MANAGE_USERS = "manage_users"
    VIEW_USERS = "view_users"
    
    # Teachers
    MANAGE_TEACHERS = "manage_teachers"
    EDIT_OWN_PROFILE = "edit_own_profile"
    VIEW_TEACHERS = "view_teachers"
    
    # Students
    MANAGE_STUDENTS = "manage_students"
    CREATE_STUDENTS = "create_students"
    EDIT_STUDENTS = "edit_students"
    VIEW_ALL_STUDENTS = "view_all_students"
    VIEW_BATCH_STUDENTS = "view_batch_students"
    VIEW_OWN_DATA = "view_own_data"
    
    # Batches
    MANAGE_BATCHES = "manage_batches"
    VIEW_ALL_BATCHES = "view_all_batches"
    VIEW_ASSIGNED_BATCHES = "view_assigned_batches"
    
    # Attendance
    MARK_ATTENDANCE = "mark_attendance"
    EDIT_ATTENDANCE = "edit_attendance"
    VIEW_ALL_ATTENDANCE = "view_all_attendance"
    VIEW_BATCH_ATTENDANCE = "view_batch_attendance"
    VIEW_OWN_ATTENDANCE = "view_own_attendance"
    
    # Fees
    MANAGE_FEES = "manage_fees"
    COLLECT_FEES = "collect_fees"
    VIEW_ALL_FEES = "view_all_fees"
    VIEW_OWN_FEES = "view_own_fees"
    
    # Expenses
    MANAGE_EXPENSES = "manage_expenses"
    VIEW_EXPENSES = "view_expenses"
    
    # Reports
    VIEW_FINANCIAL_REPORTS = "view_financial_reports"
    VIEW_ATTENDANCE_REPORTS = "view_attendance_reports"
    VIEW_STUDENT_REPORTS = "view_student_reports"
    
    # System
    MANAGE_RECOVERY = "manage_recovery"
    VIEW_AUDIT_LOGS = "view_audit_logs"
    MANAGE_SYSTEM_SETTINGS = "manage_system_settings"
```

---

## 🛡️ Implementation Strategy

### Backend (FastAPI):

1. **User Model Enhancement:**
   ```python
   class User:
       role: UserRole  # Enum
       permissions: JSON  # Overrides for custom permissions
       is_active: bool
       institute_id: int  # For multi-tenant (future)
   ```

2. **Permission Middleware:**
   ```python
   def require_permission(permission: str):
       def decorator(func):
           async def wrapper(*args, current_user: User, **kwargs):
               if not has_permission(current_user, permission):
                   raise HTTPException(403, "Insufficient permissions")
               return await func(*args, current_user=current_user, **kwargs)
           return wrapper
       return decorator
   ```

3. **Route Protection:**
   ```python
   @router.post("/teachers/")
   @require_permission(Permission.MANAGE_TEACHERS)
   async def create_teacher(...):
       pass
   ```

### Android App:

1. **Session Management:**
   ```kotlin
   object UserSession {
       var role: UserRole
       var permissions: Set<String>
       
       fun hasPermission(permission: String): Boolean
       fun canAccess(feature: String): Boolean
   }
   ```

2. **UI Visibility:**
   ```kotlin
   if (UserSession.hasPermission("manage_teachers")) {
       btnAddTeacher.visibility = View.VISIBLE
   } else {
       btnAddTeacher.visibility = View.GONE
   }
   ```

3. **Menu Filtering:**
   ```kotlin
   fun getFilteredMenuItems(): List<MenuItem> {
       return allMenuItems.filter { item ->
           item.requiredPermission == null ||
           UserSession.hasPermission(item.requiredPermission)
       }
   }
   ```

---

## 🔄 Data Scoping

### Teacher Scope:
```sql
-- Teachers only see their assigned batches
SELECT * FROM batches 
WHERE teacher_id = current_user.teacher_id
```

### Student Scope:
```sql
-- Students only see their own data
SELECT * FROM attendance 
WHERE student_id = current_user.student_id
```

### Parent Scope:
```sql
-- Parents see their children's data
SELECT * FROM students 
WHERE id IN (
    SELECT student_id FROM parent_student_mapping 
    WHERE parent_user_id = current_user.id
)
```

---

## 📱 Android UI Adaptation

### Dashboard Menu by Role:

**Super Admin / Admin:**
- Teachers
- Students
- Batches
- Attendance
- Fees
- Expenses
- Reports
- User Management
- Recovery
- Settings

**Teacher:**
- My Batches
- Mark Attendance
- View Students
- Reports (limited)

**Accountant:**
- Collect Fees
- Manage Expenses
- Financial Reports
- View Students (read-only)

**Reception:**
- Add Student
- View Batches
- View Fee Status

**Student:**
- My Attendance
- My Fees
- My Batch Schedule
- Download Receipts

**Parent:**
- Child's Attendance
- Child's Fees
- Child's Schedule
- Payment

---

## 🚀 Implementation Phases

### Phase 1: Foundation (Day 1-2)
- [ ] Update User model with roles
- [ ] Create permission mapping
- [ ] Implement permission middleware
- [ ] Add role to JWT token

### Phase 2: Backend Protection (Day 3-4)
- [ ] Protect all routes with permissions
- [ ] Add data scoping for teachers
- [ ] Add data scoping for students/parents
- [ ] Add audit logging

### Phase 3: Android UI (Day 5-6)
- [ ] Store user role in session
- [ ] Filter navigation menu by role
- [ ] Hide/show features by permission
- [ ] Role-specific dashboards

### Phase 4: User Management (Day 7-8)
- [ ] Backend: User CRUD endpoints
- [ ] Backend: Role assignment API
- [ ] Android: User management UI
- [ ] Android: Role selection

### Phase 5: Testing & Polish (Day 9-10)
- [ ] Test all role scenarios
- [ ] Fix edge cases
- [ ] Documentation
- [ ] Deploy

---

## ✅ Next Steps

1. **Approve this design** - Review and confirm roles/permissions
2. **Implement backend** - User model, permissions, middleware
3. **Implement Android** - Session management, UI filtering
4. **Test thoroughly** - Each role scenario
5. **Deploy** - Staged rollout

Would you like me to proceed with implementation?
