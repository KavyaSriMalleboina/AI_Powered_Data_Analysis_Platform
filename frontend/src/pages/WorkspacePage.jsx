import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { apiFetch } from "../services/api";
import "../styles/WorkspacePage.css";

export default function WorkspacePage() {
    const { user, setUser } = useAuth();
    const navigate = useNavigate();

    const [menuOpen, setMenuOpen] = useState(false);
    const [loggingOut, setLoggingOut] = useState(false);
    const dropdownRef = useRef(null);

    useEffect(() => {
        const handleClickOutside = (event) => {
            if (dropdownRef.current && !dropdownRef.current.contains(event.target)) {
                setMenuOpen(false);
            }
        };

        document.addEventListener("mousedown", handleClickOutside);
        return () => document.removeEventListener("mousedown", handleClickOutside);
    }, []);

    const handleLogout = async () => {
        setLoggingOut(true);
        try {
            await apiFetch("/auth/logout", {
                method: "POST",
            });
        } catch (err) {
            // Even if network fails, clear client state and redirect to login
        } finally {
            setUser(null);
            setLoggingOut(false);
            navigate("/login", { replace: true });
        }
    };

    const getInitials = (name) => {
        if (!name) return "U";
        const parts = name.trim().split(/\s+/);
        if (parts.length === 1) return parts[0][0].toUpperCase();
        return (parts[0][0] + parts[parts.length - 1][0]).toUpperCase();
    };

    return (
        <div className="workspace-page">
            <header className="workspace-header">
                <div className="workspace-brand">
                    <div className="workspace-brand-badge">DA</div>
                    <span className="workspace-brand-name">Data Analysis Workspace</span>
                </div>

                <div className="profile-menu-container" ref={dropdownRef}>
                    <button
                        type="button"
                        className="profile-icon-btn"
                        onClick={() => setMenuOpen((prev) => !prev)}
                        aria-label="Open profile menu"
                        aria-expanded={menuOpen}
                    >
                        {getInitials(user?.name)}
                    </button>

                    {menuOpen && (
                        <div className="profile-dropdown" role="menu">
                            <div className="profile-info">
                                <p className="profile-name">{user?.name || "User"}</p>
                                <p className="profile-email">{user?.email || ""}</p>
                            </div>

                            <div className="profile-divider" />

                            <button
                                type="button"
                                className="profile-logout-btn"
                                onClick={handleLogout}
                                disabled={loggingOut}
                                role="menuitem"
                            >
                                {loggingOut ? "Signing out..." : "Sign out"}
                            </button>
                        </div>
                    )}
                </div>
            </header>

            <main className="workspace-content">
                <div className="workspace-empty-card">
                    <h1>Welcome, {user?.name || "Analyst"}</h1>
                    <p>
                        Your authentication is live and ready. Next up: workspace management.
                    </p>
                </div>
            </main>
        </div>
    );
}