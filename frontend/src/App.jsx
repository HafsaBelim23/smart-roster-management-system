import { useEffect, useState } from "react";
import "./App.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function App() {
  const [year, setYear] = useState(2027);
  const [month, setMonth] = useState(1);

  const [brandId, setBrandId] = useState("");
  const [processId, setProcessId] = useState("");
  const [employeeId, setEmployeeId] = useState("");
  const [podId, setPodId] = useState("");

  const [roster, setRoster] = useState([]);
  const [validation, setValidation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const [editingEntry, setEditingEntry] = useState(null);
  const [newEmployeeId, setNewEmployeeId] = useState("");
  const [eligibleEmployees, setEligibleEmployees] = useState([]);

  const [filterOptions, setFilterOptions] = useState({
  brands: [],
  processes: [],
  employees: [],
  pods: []
  });

  const [stats, setStats] = useState({
  total_employees: 0,
  total_brands: 0,
  total_processes: 0,
  total_assignments: 0
  });

  // Load monthly roster
  async function loadRoster(clearMessage = true) {
  setLoading(true);

  if (clearMessage) {
    setMessage("");
  }

    try {
      const params = new URLSearchParams();

      if (brandId) params.append("brand_id", brandId);
      if (processId) params.append("process_id", processId);
      if (employeeId) params.append("employee_id", employeeId);
      if (podId) params.append("pod_id", podId);

      const query = params.toString();

      const url = `${API}/roster/${year}/${month}${
        query ? `?${query}` : ""
      }`;

      const response = await fetch(url);

      if (!response.ok) {
        throw new Error("Unable to load roster");
      }

      const data = await response.json();
      setRoster(data);
    } catch (error) {
      setMessage(
        error.message + ". Check whether the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  // Generate monthly roster
  async function generateRoster() {
    setMessage("");

    try {
      const response = await fetch(
        `${API}/roster/generate/${year}/${month}`,
        { method: "POST" }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Generation failed");
      }

      setMessage(data.message);
      setValidation(null);

      await loadRoster();
    } catch (error) {
      setMessage(error.message);
    }
  }

  // Validate monthly roster
  async function validateRoster() {
    setMessage("");

    try {
      const response = await fetch(
        `${API}/roster/validate/${year}/${month}`
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Validation failed");
      }

      setValidation(data);
    } catch (error) {
      setMessage(error.message);
    }
  }

  // Save manual reassignment
  async function saveReassignment(entryId) {
    if (!newEmployeeId || Number(newEmployeeId) <= 0) {
      setMessage("Please enter a valid employee ID.");
      return;
    }

    try {
      const response = await fetch(
        `${API}/roster/entry/${entryId}`,
        {
          method: "PATCH",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            employee_id: Number(newEmployeeId),
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "Unable to update assignment"
        );
      }

      setMessage(
        `Assignment updated successfully. New employee: ${data.employee_name}`
      );

      setEditingEntry(null);
      setNewEmployeeId("");
      setValidation(null);

      await loadRoster(false);
    } catch (error) {
      setMessage(error.message);
    }
  }

  async function loadStats() {
  try {
    const response = await fetch(`${API}/roster/dashboard/stats`);
    const data = await response.json();

    if (!response.ok) {
      throw new Error("Unable to load dashboard stats");
    }

    setStats(data);
  } catch (error) {
    console.error(error);
  }
}

  async function loadFilterOptions() {
  try {
    const response = await fetch(`${API}/roster/filters/options`);

    if (!response.ok) {
      throw new Error("Unable to load filter options");
    }

    const data = await response.json();
    setFilterOptions(data);

  } catch (error) {
    console.error(error);
  }
}

async function loadEligibleEmployees(entryId) {
  try {
    const response = await fetch(
      `${API}/roster/entry/${entryId}/eligible-employees`
    );

    if (!response.ok) {
      throw new Error("Unable to load eligible employees");
    }

    const data = await response.json();
    setEligibleEmployees(data);

  } catch (error) {
    setMessage(error.message);
    setEligibleEmployees([]);
  }
}

  // Automatically load roster when filters change
  useEffect(() => {
  loadRoster();
  loadStats();
}, [year, month, brandId, processId, employeeId, podId]);

  useEffect(() => {
    loadFilterOptions();
  }, []);
  return (
    <div className="app">

      {/* Sidebar */}
      <aside className="sidebar">
        <div className="logo">
          <div className="logo-icon">SR</div>
          <div>
            <h2>SmartRoster</h2>
            <span>Management System</span>
          </div>
        </div>

        <p className="nav-heading">WORKSPACE</p>

        <div className="nav-item active">
          ▦ &nbsp; Dashboard
        </div>

        <div className="nav-item">
          ▤ &nbsp; Monthly Roster
        </div>

        <div className="nav-item">
          ♙ &nbsp; Employees
        </div>

        <div className="nav-item">
          ◇ &nbsp; Brands & Processes
        </div>

        <div className="sidebar-bottom">
          <div className="profile-avatar">A</div>
          <div>
            <strong>Administrator</strong>
            <span>Roster Manager</span>
          </div>
        </div>
      </aside>

      {/* Main dashboard */}
      <main className="main">

        <header className="topbar">
          <div>
            <p className="eyebrow">WORKFORCE MANAGEMENT</p>
            <h1>Dashboard</h1>
            <p className="subtitle">
              Manage employee schedules and monthly assignments.
            </p>
          </div>

          <div className="date-label">
            {new Date(year, month - 1).toLocaleString("en", {
              month: "long",
              year: "numeric",
            })}
          </div>
        </header>

        {/* Summary cards */}
        <section className="summary-grid">

          <div className="summary-card">
            <span>Total Assignments</span>
            <h2>{stats.total_assignments}</h2>
            <p>Scheduled roster entries</p>
          </div>

          <div className="summary-card">
            <span>Active Employees</span>
            <h2>{stats.total_employees}</h2>
            <p>Currently active employees</p>
          </div>

          <div className="summary-card">
            <span>Brands</span>
            <h2>{stats.total_brands}</h2>
            <p>Currently active brands</p>
          </div>

          <div className="summary-card">
          <span>Total Processes</span>
          <h2>{stats.total_processes}</h2>
          <p>Available business processes</p>
        </div>

          <div className="summary-card">
            <span>Roster Status</span>

            <h2 className="status-text">
              {validation
                ? validation.is_valid
                  ? "Valid"
                  : "Issues"
                : "Pending"}
            </h2>

            <p>
              {validation
                ? `${validation.total_conflicts} conflicts found`
                : "Run validation to check"}
            </p>
          </div>

        </section>

        {/* Monthly roster panel */}
        <section className="panel">

          <div className="panel-header">
            <div>
              <h2>Monthly Roster</h2>
              <p>View and manage employee assignments.</p>
            </div>

            <div className="actions">
              <button
                className="secondary-btn"
                onClick={validateRoster}
              >
                Validate
              </button>

              <button
                className="primary-btn"
                onClick={generateRoster}
              >
                + Generate Roster
              </button>
            </div>
          </div>
          
          {/* Filters */}
          <div className="filters">

            <label>
              Year
              <input
                type="number"
                value={year}
                onChange={(e) => setYear(Number(e.target.value))}
              />
            </label>

            <label>
              Month
              <select
                value={month}
                onChange={(e) => setMonth(Number(e.target.value))}
              >
                {Array.from({ length: 12 }, (_, i) => (
                  <option key={i + 1} value={i + 1}>
                    {new Date(2027, i).toLocaleString("en", {
                      month: "long",
                    })}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Brand
              <select
                value={brandId}
                onChange={(e) => setBrandId(e.target.value)}
              >
                <option value="">All Brands</option>
                {filterOptions.brands.map((brand) => (
                  <option key={brand.id} value={brand.id}>
                    {brand.name}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Process
              <select
                value={processId}
                onChange={(e) => setProcessId(e.target.value)}
              >
                <option value="">All Processes</option>
                {filterOptions.processes.map((process) => (
                  <option key={process.id} value={process.id}>
                    {process.name}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Employee
              <select
                value={employeeId}
                onChange={(e) => setEmployeeId(e.target.value)}
              >
                <option value="">All Employees</option>
                {filterOptions.employees.map((employee) => (
                  <option key={employee.id} value={employee.id}>
                    {employee.name}
                  </option>
                ))}
              </select>
            </label>

            <label>
              Pod
              <select
                value={podId}
                onChange={(e) => setPodId(e.target.value)}
              >
                <option value="">All Pods</option>
                {filterOptions.pods.map((pod) => (
                  <option key={pod.id} value={pod.id}>
                    {pod.name}
                  </option>
                ))}
              </select>
            </label>

          </div>

          {/* Messages */}
          {message && (
            <div className="message">
              {message}
            </div>
          )}

          {/* Validation result */}
          {validation && (
            <div
              className={`validation-result ${
                validation.is_valid ? "valid" : "invalid"
              }`}
            >
              <strong>
                {validation.is_valid
                  ? "Roster validation passed"
                  : "Roster validation found conflicts"}
              </strong>

              <span>
                {validation.total_conflicts} total conflicts
              </span>
            </div>
          )}

          {/* Table heading */}
          <div className="table-heading">
            <h3>Assignment Records</h3>
            <span>{roster.length} records</span>
          </div>

          {/* Roster table */}
          <div className="table-wrapper">

            <table>
              <thead>
                <tr>
                  <th>DATE</th>
                  <th>EMPLOYEE</th>
                  <th>BRAND</th>
                  <th>PROCESS</th>
                  <th>STATUS</th>
                  <th>ACTION</th>
                </tr>
              </thead>

              <tbody>

                {loading ? (
                  <tr>
                    <td colSpan="6" className="empty">
                      Loading roster...
                    </td>
                  </tr>
                ) : roster.length === 0 ? (
                  <tr>
                    <td colSpan="6" className="empty">
                      No roster records found.
                    </td>
                  </tr>
                ) : (
                  roster.map((entry) => (
                    <tr key={entry.id}>

                      <td>{entry.date}</td>

                      <td>
                        <strong>{entry.employee_name}</strong>
                        <small>ID: {entry.employee_id}</small>
                      </td>

                      <td>{entry.brand}</td>

                      <td>{entry.process}</td>

                      <td>
                        <span className="scheduled">
                          {entry.status}
                        </span>
                      </td>

                      <td>
                        {editingEntry === entry.id ? (

                          <div className="edit-controls">

                                                      
                          <select
                            value={newEmployeeId}
                            onChange={(e) => setNewEmployeeId(e.target.value)}
                          >
                            <option value="">Select Employee</option>

                            {eligibleEmployees.map((employee) => (
                              <option key={employee.id} value={employee.id}>
                                {employee.name}
                              </option>
                            ))}
                          </select>


                            <button
                              className="primary-btn"
                              onClick={() =>
                                saveReassignment(entry.id)
                              }
                            >
                              Save
                            </button>

                            <button
                              className="secondary-btn"
                              onClick={() => {
                              setEditingEntry(null);
                              setNewEmployeeId("");
                              setEligibleEmployees([]);
                            }}
                            >
                              Cancel
                            </button>

                          </div>

                        ) : (

                          <button
                            className="secondary-btn"
                            onClick={() => {
                              setEditingEntry(entry.id);
                              setNewEmployeeId("");
                              loadEligibleEmployees(entry.id);
                            }}
                          >
                            Edit
                          </button>

                        )}
                      </td>

                    </tr>
                  ))
                )}

              </tbody>
            </table>

          </div>

        </section>

        <footer>
          SmartRoster Management System · Workforce scheduling platform
        </footer>

      </main>
    </div>
  );
}

export default App;
