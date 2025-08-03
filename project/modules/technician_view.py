# modules/technician_view.py (COMPLETE AND CORRECTED with localized Image Deletion Confirmation)

import streamlit as st
import os
import datetime
from config import DEFAULT_INSTALLATION_STEPS, UPLOAD_DIR

def show_technician_view(db_manager):
    st.subheader("LINAC Installation Checklist")

    # --- Session State for Selection and Deletion Confirmation ---
    if 'selected_installation_id' not in st.session_state:
        st.session_state['selected_installation_id'] = None
    if 'delete_confirm_id' not in st.session_state:
        st.session_state['delete_confirm_id'] = None
    if 'delete_confirm_title' not in st.session_state:
        st.session_state['delete_confirm_title'] = None

    # --- Session State for File Uploader Reset ---
    if 'uploader_reset_keys' not in st.session_state:
        st.session_state['uploader_reset_keys'] = {}

    # --- Session State for Photo Deletion Confirmation (NOW A DICTIONARY) ---
    if 'photo_delete_confirmations' not in st.session_state:
        st.session_state['photo_delete_confirmations'] = {} # {step_id: {'photo_id': X, 'photo_path': 'Y'}}

    # Get all installations to display them for management
    current_installations = db_manager.get_all_installations()

    # --- Manage Existing Installations Section ---
    st.subheader("Manage Existing Installations")
    st.info("Select an installation to view/edit its steps, or click 🗑️ to delete it.")

    if current_installations:
        sorted_installations = sorted(current_installations, key=lambda x: x[1])

        for inst_id, inst_title, inst_date, inst_status in sorted_installations:
            col_title, col_select, col_delete = st.columns([0.6, 0.15, 0.15])

            with col_title:
                st.write(f"**{inst_title}** *(Status: {inst_status})*")
            with col_select:
                if st.button("Select", key=f"select_inst_{inst_id}"):
                    st.session_state['selected_installation_id'] = inst_id
                    st.session_state['delete_confirm_id'] = None
                    st.session_state['delete_confirm_title'] = None
                    # Clear any pending photo deletion confirmations when changing installation
                    st.session_state['photo_delete_confirmations'] = {}
                    st.rerun()
            with col_delete:
                if st.button("🗑️", key=f"delete_inst_{inst_id}"):
                    st.session_state['delete_confirm_id'] = inst_id
                    st.session_state['delete_confirm_title'] = inst_title
                    st.rerun()

        st.markdown("---")
    else:
        st.info("No ongoing installations found. Create a new one below.")

    # --- Installation Deletion Confirmation Modal ---
    if st.session_state['delete_confirm_id']:
        st.warning(f"Are you sure you want to delete installation **'{st.session_state['delete_confirm_title']}'**? This will also delete all its associated steps and photos. This action cannot be undone.")

        col_confirm_yes, col_confirm_no = st.columns(2)
        with col_confirm_yes:
            if st.button("Yes, Delete Permanently", key="confirm_delete_btn"):
                db_manager.delete_installation(st.session_state['delete_confirm_id'])
                st.success(f"Installation '{st.session_state['delete_confirm_title']}' deleted successfully.")

                st.session_state['delete_confirm_id'] = None
                st.session_state['delete_confirm_title'] = None

                if st.session_state['selected_installation_id'] == st.session_state['delete_confirm_id']:
                    st.session_state['selected_installation_id'] = None

                st.rerun()
        with col_confirm_no:
            if st.button("Cancel", key="cancel_delete_btn"):
                st.session_state['delete_confirm_id'] = None
                st.session_state['delete_confirm_title'] = None
                st.rerun()

    # --- Create New Installation Section ---
    st.subheader("Create New Installation")
    new_project_title = st.text_input("Enter new project title:", key="new_project_title_input")
    if st.button("Create Project", key="create_project_button"):
        if new_project_title:
            added_id = db_manager.add_installation(new_project_title)
            if added_id:
                st.success(f"Project '{new_project_title}' created successfully!")
                st.session_state['selected_installation_id'] = added_id
                st.rerun()
            else:
                st.error(f"Project title '{new_project_title}' already exists. Please choose a different title.")
        else:
            st.warning("Please enter a project title.")
    st.markdown("---")

    # --- Detailed Installation View ---
    current_installation_id_for_display = st.session_state['selected_installation_id']
    if current_installation_id_for_display:
        installation_info = db_manager.get_installation_by_id(current_installation_id_for_display)

        if installation_info:
            st.write(f"--- **Current Installation: {installation_info[1]}** (Status: {installation_info[3]}) ---")
        else:
            st.warning("The previously selected installation no longer exists. Please select another installation from the list above.")
            st.session_state['selected_installation_id'] = None
            st.rerun()
            return

        st.subheader(f"Steps for: {installation_info[1]}")
        for i, step_desc in enumerate(DEFAULT_INSTALLATION_STEPS):
            step_data = db_manager.get_step_by_desc(current_installation_id_for_display, step_desc)

            step_id = None
            is_completed_db = False
            comments_db = ""

            if step_data:
                step_id, is_completed_db, comments_db = step_data
                is_completed_db = bool(is_completed_db)
            else:
                step_id = db_manager.add_step(current_installation_id_for_display, step_desc)

            st.markdown(f"#### Step {i+1}: {step_desc}")
            col1, col2 = st.columns([0.6, 0.4])

            with col1:
                new_status = st.checkbox("Completed", value=is_completed_db, key=f"checkbox_{step_id}")
                new_comments = st.text_area("Comments", value=comments_db, key=f"comments_{step_id}")

                if new_status != is_completed_db or new_comments != comments_db:
                    db_manager.update_step(step_id, new_status, new_comments)
                    st.rerun()

            with col2:
                st.write("Upload Photo:")
                # Get or initialize the reset key for this specific uploader
                if step_id not in st.session_state['uploader_reset_keys']:
                    st.session_state['uploader_reset_keys'][step_id] = 0

                uploader_key = f"uploader_{step_id}_{st.session_state['uploader_reset_keys'][step_id]}"
                uploaded_file = st.file_uploader(f"Upload photo for Step {i+1}", type=["png", "jpg", "jpeg"], key=uploader_key)

                if uploaded_file is not None:
                    processed_flag_key = f"processed_file_for_step_{step_id}_{uploaded_file.name}_{uploaded_file.size}"
                    if not st.session_state.get(processed_flag_key, False):

                        if not os.path.exists(UPLOAD_DIR):
                            os.makedirs(UPLOAD_DIR)

                        file_extension = os.path.splitext(uploaded_file.name)[1]
                        unique_filename = f"{current_installation_id_for_display}_step_{step_id}_{datetime.datetime.now().strftime('%Y%m%d%H%M%S')}{file_extension}"
                        file_path = os.path.join(UPLOAD_DIR, unique_filename)

                        with open(file_path, "wb") as f:
                            f.write(uploaded_file.getbuffer())

                        st.success("Photo uploaded successfully!")
                        db_manager.add_photo(step_id, current_installation_id_for_display, file_path)

                        st.session_state[processed_flag_key] = True

                        st.session_state['uploader_reset_keys'][step_id] += 1
                        st.rerun()

                # Display existing photos from the database with delete buttons
                existing_photos = db_manager.get_photos_for_step(step_id)
                if existing_photos:
                    st.write("Existing Photos:")
                    # Photo gallery with delete buttons
                    photo_cols = st.columns(3) # Display 3 photos per row
                    for photo_idx, (photo_id, p_path) in enumerate(existing_photos):
                        with photo_cols[photo_idx % 3]: # Cycle through columns
                            if os.path.exists(p_path):
                                st.image(p_path, width=150)
                                # Display delete button
                                if st.button("🗑️ Delete", key=f"delete_photo_{photo_id}"):
                                    st.session_state['photo_delete_confirmations'][step_id] = {
                                        'photo_id': photo_id,
                                        'photo_path': p_path
                                    }
                                    st.rerun()
                            else:
                                st.warning(f"Photo not found: {os.path.basename(p_path)}")
                                if st.button(f"🗑️ Delete DB entry (Missing file)", key=f"delete_missing_db_{photo_id}"):
                                    if db_manager.delete_photo(photo_id): # This deletes only the DB entry if file is missing
                                        st.success("Missing photo entry deleted from database.")
                                    else:
                                        st.error("Failed to delete missing photo entry from database.")
                                    st.rerun()

                    # --- Photo Deletion Confirmation (LOCALIZED PER STEP) ---
                    # Check if there's a pending confirmation for *this* step
                    if step_id in st.session_state['photo_delete_confirmations'] and \
                       st.session_state['photo_delete_confirmations'][step_id] is not None:

                        confirm_data = st.session_state['photo_delete_confirmations'][step_id]
                        confirm_photo_id = confirm_data['photo_id']
                        confirm_photo_path = confirm_data['photo_path']
                        confirm_photo_filename = os.path.basename(confirm_photo_path)

                        st.markdown(f"**Confirmation for Photo:** {confirm_photo_filename}")
                        st.warning(f"Are you sure you want to delete **'{confirm_photo_filename}'**? This action cannot be undone.")

                        col_photo_confirm_yes, col_photo_confirm_no = st.columns(2)
                        with col_photo_confirm_yes:
                            if st.button("Yes, Delete Photo", key=f"confirm_delete_photo_btn_{confirm_photo_id}"):
                                if db_manager.delete_photo(confirm_photo_id):
                                    st.success(f"Photo '{confirm_photo_filename}' deleted successfully.")
                                else:
                                    st.error(f"Failed to delete photo '{confirm_photo_filename}'.")

                                # Clear this specific step's confirmation
                                st.session_state['photo_delete_confirmations'][step_id] = None
                                st.rerun()
                        with col_photo_confirm_no:
                            if st.button("Cancel Photo Deletion", key=f"cancel_delete_photo_btn_{confirm_photo_id}"):
                                # Clear this specific step's confirmation
                                st.session_state['photo_delete_confirmations'][step_id] = None
                                st.rerun()
                else:
                    st.info("No photos yet for this step.")
            st.markdown("---")

    else:
        st.info("No installation selected. Select an installation from the list above to view or edit its details, or create a new one.")