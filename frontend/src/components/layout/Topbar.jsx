import { useState, useRef, useEffect } from "react";
import { useAuth } from "../../context/AuthContext";

export default function Topbar({ activeWorkspace }) {
    const { user, logout } = useAuth();
    const [menuOpen, setMenuOpen] = useState(false);
    const dropdownRef = useRef(null);

    useEffect(() => {
        const handleClickOutside = (e) => {
            if (dropdownRef.current && !dropdownRef.current.contains(e.target)) {
                setMenuOpen(false);
            }
        };
        document.addEventListener("mousedown", handleClickOutside);
        return () => document.removeEventListener("mousedown", handleClickOutside);
    }, []);

    const initials = (user?.name || user?.email || "U")
        .split(" ")
        .map((part) => part[0])
        .join("")
        .slice(0, 2)
        .toUpperCase();

    return (
        <header className="ws-topbar">
            <div className="ws-topbar-left">
                <span className="ws-brand">DataAnalysis</span>
                {activeWorkspace && (
                    <>
                        <span className="ws-topbar-divider">/</span>
                        <span className="ws-active-title">{activeWorkspace.title}</span>
                    </>
                )}
            </div>

            <div className="ws-profile-menu" ref={dropdownRef}>
                <button
                    type="button"
                    className="ws-avatar-btn"
                    onClick={() => setMenuOpen((prev) => !prev)}
                    aria-label="User menu"
                >
                    {initials}
                </button>

                {menuOpen && (
                    <div className="ws-profile-dropdown">
                        <div className="ws-profile-info">
                            <strong>{user?.name}</strong>
                            <span>{user?.email}</span>
                        </div>
                        <hr />
                        <button
                            type="button"
                            className="ws-logout-btn"
                            onClick={logout}
                        >
                            Log out
                        </button>
                    </div>
                )}
            </div>
        </header>
    );
}