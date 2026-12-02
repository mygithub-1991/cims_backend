# RBAC Module Visibility Control

**Date:** 2026-04-07  
**Purpose:** Control which modules/features are visible on Dashboard and Sidebar based on user role

---

## 📱 Current Modules

### Dashboard Cards (DashboardActivity):
1. Students
2. Teachers
3. Batches
4. Attendance
5. Fees
6. Expenses
7. Reports

### Sidebar Menu (BaseNavigationActivity):
1. Dashboard
2. Students
3. Teachers
4. Batches
5. Attendance
6. Fees
7. Expenses
8. Reports
9. Recovery
10. Logout

---

## 🎭 Module Visibility by Role

### 1. **SUPER_ADMIN & ADMIN**
**Dashboard Cards:**
- ✅ Students
- ✅ Teachers
- ✅ Batches
- ✅ Attendance
- ✅ Fees
- ✅ Expenses
- ✅ Reports

**Sidebar Menu:**
- ✅ Dashboard
- ✅ Students
- ✅ Teachers
- ✅ Batches
- ✅ Attendance
- ✅ Fees
- ✅ Expenses
- ✅ Reports
- ✅ Recovery (deleted records)
- ✅ User Management (NEW)
- ✅ Logout

**All modules visible - full access**

---

### 2. **TEACHER**
**Dashboard Cards:**
- ✅ Students (batch students only)
- ✅ Batches (assigned batches)
- ✅ Attendance (mark for own batches)
- ✅ Reports (limited: own batch reports)

**Sidebar Menu:**
- ✅ Dashboard
- ✅ My Batches (renamed from Batches)
- ✅ My Students (renamed from Students)
- ✅ Attendance (limited scope)
- ✅ Reports (limited scope)
- ✅ Logout

**Hidden:**
- ❌ Teachers (can't manage other teachers)
- ❌ Fees (can't manage finances)
- ❌ Expenses (can't manage finances)
- ❌ Recovery (can't restore deleted records)
- ❌ User Management

---

### 3. **ACCOUNTANT**
**Dashboard Cards:**
- ✅ Students (view for fee collection)
- ✅ Fees (collect & manage)
- ✅ Expenses (manage)
- ✅ Reports (financial reports)

**Sidebar Menu:**
- ✅ Dashboard
- ✅ Students (read-only)
- ✅ Fees
- ✅ Expenses
- ✅ Financial Reports
- ✅ Logout

**Hidden:**
- ❌ Teachers
- ❌ Batches
- ❌ Attendance
- ❌ Recovery
- ❌ User Management

---

### 4. **RECEPTION**
**Dashboard Cards:**
- ✅ Students (add/edit)
- ✅ Batches (view schedules)
- ✅ Fees (view status only)

**Sidebar Menu:**
- ✅ Dashboard
- ✅ Students
- ✅ Batches (read-only)
- ✅ Fee Status (view only)
- ✅ Logout

**Hidden:**
- ❌ Teachers
- ❌ Attendance
- ❌ Expenses
- ❌ Reports
- ❌ Recovery
- ❌ User Management

---

### 5. **STUDENT**
**Dashboard Cards:**
- ✅ My Attendance
- ✅ My Fees
- ✅ My Batch Schedule
- ✅ Download Receipts

**Sidebar Menu:**
- ✅ Dashboard
- ✅ My Attendance
- ✅ My Fees
- ✅ My Schedule
- ✅ Receipts
- ✅ Logout

**Hidden:**
- ❌ Students (can't see other students)
- ❌ Teachers
- ❌ Batches (only see own batch)
- ❌ All management features

---

### 6. **PARENT**
**Dashboard Cards:**
- ✅ Child's Attendance
- ✅ Child's Fees (pay online)
- ✅ Child's Schedule
- ✅ Download Receipts

**Sidebar Menu:**
- ✅ Dashboard
- ✅ Child's Attendance
- ✅ Child's Fees
- ✅ Child's Schedule
- ✅ Payment
- ✅ Receipts
- ✅ Logout

**Hidden:**
- ❌ All management features
- ❌ Can only see child's data

---

## 🔧 Implementation Strategy

### Backend: Role-Based Module List API

**New Endpoint:** `GET /api/auth/modules`

Returns available modules based on user role:

```python
# app/routers/auth.py

from enum import Enum
from typing import List, Dict

class ModuleType(str, Enum):
    DASHBOARD = "dashboard"
    STUDENTS = "students"
    TEACHERS = "teachers"
    BATCHES = "batches"
    ATTENDANCE = "attendance"
    FEES = "fees"
    EXPENSES = "expenses"
    REPORTS = "reports"
    RECOVERY = "recovery"
    USER_MANAGEMENT = "user_management"

class Module:
    def __init__(self, id: str, name: str, icon: str, permission: str = None):
        self.id = id
        self.name = name
        self.icon = icon
        self.permission = permission

# Module definitions
MODULES = {
    ModuleType.DASHBOARD: Module("dashboard", "Dashboard", "ic_dashboard"),
    ModuleType.STUDENTS: Module("students", "Students", "ic_students", "view_all_students"),
    ModuleType.TEACHERS: Module("teachers", "Teachers", "ic_teachers", "view_teachers"),
    ModuleType.BATCHES: Module("batches", "Batches", "ic_batches", "view_all_batches"),
    ModuleType.ATTENDANCE: Module("attendance", "Attendance", "ic_attendance", "mark_attendance"),
    ModuleType.FEES: Module("fees", "Fees", "ic_fees", "view_all_fees"),
    ModuleType.EXPENSES: Module("expenses", "Expenses", "ic_expenses", "view_expenses"),
    ModuleType.REPORTS: Module("reports", "Reports", "ic_reports", "view_financial_reports"),
    ModuleType.RECOVERY: Module("recovery", "Recovery", "ic_recovery", "manage_recovery"),
    ModuleType.USER_MANAGEMENT: Module("users", "User Management", "ic_users", "manage_users"),
}

# Role-based module mapping
ROLE_MODULES = {
    UserRole.SUPER_ADMIN: [
        ModuleType.DASHBOARD,
        ModuleType.STUDENTS,
        ModuleType.TEACHERS,
        ModuleType.BATCHES,
        ModuleType.ATTENDANCE,
        ModuleType.FEES,
        ModuleType.EXPENSES,
        ModuleType.REPORTS,
        ModuleType.RECOVERY,
        ModuleType.USER_MANAGEMENT,
    ],
    UserRole.ADMIN: [
        ModuleType.DASHBOARD,
        ModuleType.STUDENTS,
        ModuleType.TEACHERS,
        ModuleType.BATCHES,
        ModuleType.ATTENDANCE,
        ModuleType.FEES,
        ModuleType.EXPENSES,
        ModuleType.REPORTS,
        ModuleType.RECOVERY,
        ModuleType.USER_MANAGEMENT,
    ],
    UserRole.TEACHER: [
        ModuleType.DASHBOARD,
        ModuleType.BATCHES,      # "My Batches"
        ModuleType.STUDENTS,     # "My Students"
        ModuleType.ATTENDANCE,   # Own batches only
        ModuleType.REPORTS,      # Limited reports
    ],
    UserRole.ACCOUNTANT: [
        ModuleType.DASHBOARD,
        ModuleType.STUDENTS,     # Read-only
        ModuleType.FEES,
        ModuleType.EXPENSES,
        ModuleType.REPORTS,      # Financial only
    ],
    UserRole.RECEPTION: [
        ModuleType.DASHBOARD,
        ModuleType.STUDENTS,
        ModuleType.BATCHES,      # Read-only
        ModuleType.FEES,         # View status only
    ],
    UserRole.STUDENT: [
        ModuleType.DASHBOARD,
        # Custom modules - handled separately
    ],
    UserRole.PARENT: [
        ModuleType.DASHBOARD,
        # Custom modules - handled separately
    ],
}

@router.get("/modules")
async def get_user_modules(current_user: User = Depends(get_current_user)) -> Dict:
    """Get available modules for current user based on role"""
    
    module_list = ROLE_MODULES.get(current_user.role, [])
    
    modules = []
    for module_type in module_list:
        module = MODULES[module_type]
        
        # Check if user has permission for this module
        if module.permission is None or has_permission(current_user, module.permission):
            modules.append({
                "id": module.id,
                "name": module.name,
                "icon": module.icon,
                "enabled": True
            })
    
    return {
        "role": current_user.role,
        "modules": modules
    }
```

---

### Android: Dynamic Module Loading

**1. Create ModuleConfig Data Class:**

```kotlin
// app/src/main/java/com/p4mindset/tutorials/models/ModuleConfig.kt

package com.p4mindset.tutorials.models

data class ModuleConfig(
    val id: String,
    val name: String,
    val icon: String,
    val enabled: Boolean
)

data class UserModulesResponse(
    val role: String,
    val modules: List<ModuleConfig>
)
```

**2. Update SessionManager to Store Role:**

```kotlin
// app/src/main/java/com/p4mindset/tutorials/auth/SessionManager.kt

class SessionManager(context: Context) {
    private val prefs = context.getSharedPreferences(PREF_NAME, Context.MODE_PRIVATE)
    
    companion object {
        private const val PREF_NAME = "user_session"
        private const val KEY_AUTH_TOKEN = "auth_token"
        private const val KEY_USER_ID = "user_id"
        private const val KEY_USER_ROLE = "user_role"  // NEW
        private const val KEY_MODULES = "user_modules" // NEW
    }
    
    fun saveUserRole(role: String) {
        prefs.edit().putString(KEY_USER_ROLE, role).apply()
    }
    
    fun getUserRole(): String? {
        return prefs.getString(KEY_USER_ROLE, null)
    }
    
    fun saveUserModules(modules: String) {
        prefs.edit().putString(KEY_MODULES, modules).apply()
    }
    
    fun getUserModules(): String? {
        return prefs.getString(KEY_MODULES, null)
    }
    
    fun hasModule(moduleId: String): Boolean {
        val modulesJson = getUserModules() ?: return false
        // Parse JSON and check if module exists
        // (use Gson or kotlinx.serialization)
        return true // placeholder
    }
}
```

**3. Update DashboardActivity with Dynamic Module Visibility:**

```kotlin
// app/src/main/java/com/p4mindset/tutorials/DashboardActivity.kt

class DashboardActivity : BaseNavigationActivity() {
    
    private lateinit var sessionManager: SessionManager
    
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        
        sessionManager = SessionManager(this)
        
        // Load module configuration from backend
        loadUserModules()
        
        setContentView(R.layout.activity_dashboard_with_drawer)
        setupNavigationDrawer(R.id.toolbar, "Dashboard")
        
        // Setup modules with visibility control
        setupModules()
    }
    
    private fun setupModules() {
        // Students module
        findViewById<MaterialCardView>(R.id.cardStudents)?.apply {
            if (sessionManager.hasModule("students")) {
                visibility = View.VISIBLE
                setOnClickListener {
                    startActivity(Intent(this@DashboardActivity, StudentListActivity::class.java))
                }
            } else {
                visibility = View.GONE
            }
        }
        
        // Teachers module
        findViewById<MaterialCardView>(R.id.cardTeachers)?.apply {
            if (sessionManager.hasModule("teachers")) {
                visibility = View.VISIBLE
                setOnClickListener {
                    startActivity(Intent(this@DashboardActivity, TeacherListActivity::class.java))
                }
            } else {
                visibility = View.GONE
            }
        }
        
        // Batches module
        findViewById<MaterialCardView>(R.id.cardBatches)?.apply {
            if (sessionManager.hasModule("batches")) {
                visibility = View.VISIBLE
                // Update label for teachers
                if (sessionManager.getUserRole() == "TEACHER") {
                    findViewById<TextView>(R.id.tvBatchesTitle)?.text = "My Batches"
                }
                setOnClickListener {
                    startActivity(Intent(this@DashboardActivity, BatchListActivity::class.java))
                }
            } else {
                visibility = View.GONE
            }
        }
        
        // Attendance module
        findViewById<MaterialCardView>(R.id.cardAttendance)?.apply {
            if (sessionManager.hasModule("attendance")) {
                visibility = View.VISIBLE
                setOnClickListener {
                    startActivity(Intent(this@DashboardActivity, AttendanceActivity::class.java))
                }
            } else {
                visibility = View.GONE
            }
        }
        
        // Fees module
        findViewById<MaterialCardView>(R.id.cardFees)?.apply {
            if (sessionManager.hasModule("fees")) {
                visibility = View.VISIBLE
                setOnClickListener {
                    startActivity(Intent(this@DashboardActivity, FeeActivity::class.java))
                }
            } else {
                visibility = View.GONE
            }
        }
        
        // Expenses module
        findViewById<MaterialCardView>(R.id.cardExpenses)?.apply {
            if (sessionManager.hasModule("expenses")) {
                visibility = View.VISIBLE
                setOnClickListener {
                    startActivity(Intent(this@DashboardActivity, ExpenseActivity::class.java))
                }
            } else {
                visibility = View.GONE
            }
        }
        
        // Reports module
        findViewById<MaterialCardView>(R.id.cardReports)?.apply {
            if (sessionManager.hasModule("reports")) {
                visibility = View.VISIBLE
                setOnClickListener {
                    startActivity(Intent(this@DashboardActivity, ReportsActivity::class.java))
                }
            } else {
                visibility = View.GONE
            }
        }
    }
    
    private fun loadUserModules() {
        lifecycleScope.launch {
            try {
                val api = RetrofitClient.apiService
                val response = api.getUserModules()
                
                if (response.isSuccessful) {
                    response.body()?.let { modulesData ->
                        // Save to session
                        sessionManager.saveUserRole(modulesData.role)
                        sessionManager.saveUserModules(Gson().toJson(modulesData.modules))
                    }
                }
            } catch (e: Exception) {
                // Offline mode - use cached modules
                Log.e("Dashboard", "Failed to load modules: ${e.message}")
            }
        }
    }
}
```

**4. Update BaseNavigationActivity with Dynamic Sidebar:**

```kotlin
// app/src/main/java/com/p4mindset/tutorials/BaseNavigationActivity.kt

abstract class BaseNavigationActivity : AppCompatActivity(), NavigationView.OnNavigationItemSelectedListener {
    
    protected fun setupNavigationDrawer(toolbarId: Int, pageTitle: String) {
        // ... existing setup code ...
        
        // Filter menu items based on role
        filterMenuByRole()
    }
    
    private fun filterMenuByRole() {
        val sessionManager = SessionManager(this)
        val menu = navigationView.menu
        
        // Students
        menu.findItem(R.id.nav_students)?.isVisible = sessionManager.hasModule("students")
        
        // Teachers
        menu.findItem(R.id.nav_teachers)?.isVisible = sessionManager.hasModule("teachers")
        
        // Batches
        menu.findItem(R.id.nav_batches)?.apply {
            isVisible = sessionManager.hasModule("batches")
            if (sessionManager.getUserRole() == "TEACHER") {
                title = "My Batches"
            }
        }
        
        // Attendance
        menu.findItem(R.id.nav_attendance)?.isVisible = sessionManager.hasModule("attendance")
        
        // Fees
        menu.findItem(R.id.nav_fees)?.isVisible = sessionManager.hasModule("fees")
        
        // Expenses
        menu.findItem(R.id.nav_expenses)?.isVisible = sessionManager.hasModule("expenses")
        
        // Reports
        menu.findItem(R.id.nav_reports)?.isVisible = sessionManager.hasModule("reports")
        
        // Recovery (admin only)
        menu.findItem(R.id.nav_recovery)?.isVisible = sessionManager.hasModule("recovery")
        
        // User Management (admin only)
        menu.findItem(R.id.nav_user_management)?.isVisible = sessionManager.hasModule("user_management")
    }
}
```

---

## 🎨 UI Adaptation Examples

### Teacher Dashboard:
```
┌─────────────────────────────────┐
│ Dashboard                    ☰  │
├─────────────────────────────────┤
│                                 │
│  ┌──────────┐  ┌──────────┐   │
│  │ My       │  │ My       │   │
│  │ Batches  │  │ Students │   │
│  └──────────┘  └──────────┘   │
│                                 │
│  ┌──────────┐  ┌──────────┐   │
│  │ Mark     │  │ Batch    │   │
│  │Attendance│  │ Reports  │   │
│  └──────────┘  └──────────┘   │
│                                 │
└─────────────────────────────────┘

Sidebar:
- Dashboard
- My Batches
- My Students
- Attendance
- Reports
- Logout
```

### Accountant Dashboard:
```
┌─────────────────────────────────┐
│ Dashboard                    ☰  │
├─────────────────────────────────┤
│                                 │
│  ┌──────────┐  ┌──────────┐   │
│  │ Collect  │  │ Manage   │   │
│  │ Fees     │  │ Expenses │   │
│  └──────────┘  └──────────┘   │
│                                 │
│  ┌──────────┐  ┌──────────┐   │
│  │ View     │  │Financial │   │
│  │ Students │  │ Reports  │   │
│  └──────────┘  └──────────┘   │
│                                 │
└─────────────────────────────────┘

Sidebar:
- Dashboard
- Students (view only)
- Fees
- Expenses
- Financial Reports
- Logout
```

### Student Dashboard:
```
┌─────────────────────────────────┐
│ My Dashboard                 ☰  │
├─────────────────────────────────┤
│                                 │
│  ┌──────────┐  ┌──────────┐   │
│  │ My       │  │ My       │   │
│  │Attendance│  │ Fees     │   │
│  └──────────┘  └──────────┘   │
│                                 │
│  ┌──────────┐  ┌──────────┐   │
│  │ My       │  │ Download │   │
│  │ Schedule │  │ Receipt  │   │
│  └──────────┘  └──────────┘   │
│                                 │
└─────────────────────────────────┘

Sidebar:
- My Dashboard
- My Attendance
- My Fees
- My Schedule
- Download Receipt
- Logout
```

---

## ✅ Implementation Checklist

### Backend:
- [ ] Add `role` field to User model (enum)
- [ ] Create Module configuration constants
- [ ] Create role-to-module mapping
- [ ] Create `GET /api/auth/modules` endpoint
- [ ] Add module permission checks
- [ ] Update JWT token to include role

### Android:
- [ ] Create ModuleConfig data class
- [ ] Update SessionManager with role storage
- [ ] Add API endpoint for fetching modules
- [ ] Update DashboardActivity with dynamic visibility
- [ ] Update BaseNavigationActivity sidebar filtering
- [ ] Update LoginActivity to fetch and cache modules
- [ ] Add module label customization (e.g., "My Batches" for teachers)
- [ ] Test all roles with correct module visibility

### Testing:
- [ ] Test Super Admin - all modules visible
- [ ] Test Admin - all modules visible
- [ ] Test Teacher - only relevant modules
- [ ] Test Accountant - financial modules only
- [ ] Test Reception - limited modules
- [ ] Test Student - self-service modules
- [ ] Test Parent - child's data modules

---

## 🔄 Flow Diagram

```
┌─────────────────┐
│  User Login     │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────┐
│ Backend: Generate JWT       │
│ Include: role, permissions  │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ Android: Call /auth/modules │
│ Get list of available mods  │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ SessionManager: Cache       │
│ - role                      │
│ - modules list              │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ Dashboard: Show/Hide Cards  │
│ Based on cached modules     │
└────────┬────────────────────┘
         │
         ▼
┌─────────────────────────────┐
│ Sidebar: Filter Menu Items  │
│ Based on cached modules     │
└─────────────────────────────┘
```

---

## 📝 Summary

**Key Benefits:**
1. ✅ Centralized module control from backend
2. ✅ Dynamic UI based on user role
3. ✅ Consistent experience across dashboard and sidebar
4. ✅ Easy to add/remove modules per role
5. ✅ Backend controls what user can see
6. ✅ Android caches for offline access
7. ✅ Role-specific labels (e.g., "My Batches" for teachers)

**Implementation is backward compatible:**
- Existing users default to ADMIN role (all modules)
- No breaking changes to current functionality
- Graceful fallback to cached modules when offline

Ready to implement! 🚀
