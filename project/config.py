
import streamlit_authenticator as stauth # Keep this import

# --- Authentication Configuration ---
# NOTE: Passwords are NOT HASHED in this config for development purposes.
#       You MUST implement hashing for production.

AUTH_CONFIG = {
    'cookie': {
        'expiry_days': 30,
        'key': 'linaacKey123**&&Rajaa',
        'name': 'linac_installer_cookie'
    },
    'credentials': {
        'usernames': {
            'technician': {
                'email': 'med@gmail.com',
                'name': 'Mohamed Technician',
                'password': 'tech123' # <-- PLAIN-TEXT PASSWORD HERE
            },
            'engineer': {
                'email': 'rajaaboumdine@gmail.com',
                'name': 'Rajaa Engineer',
                'password': 'eng123' # <-- PLAIN-TEXT PASSWORD HERE
            }
        }
    },
    'preauthorized': {
        'emails': []
    }
}

# --- Default Installation Steps ---
DEFAULT_INSTALLATION_STEPS = [
    "Site Preparation & Safety Check",
    "LINAC Unpacking & Inspection",
    "Mechanical Installation of Gantry",
    "Electrical Connections & Power-Up",
    "Water Cooling System Setup",
    "Control System Integration",
    "Initial Beam Steering & Alignment",
    "Radiation Survey & Safety Interlocks Check",
    "Software Installation & Configuration",
    "Preliminary System Functionality Test",
    "Documentation & Handover"
]

# --- Database Configuration ---
DATABASE_NAME = 'database/db.db'
UPLOAD_DIR = 'uploads'