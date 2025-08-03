# modules/engineer_view.py (Corrected for photo unpacking)


import streamlit as st

import pandas as pd

import os

from config import UPLOAD_DIR

from modules.pdf_generator import generate_report_pdf  # Ensure this import is correct


# Add db_manager as an argument

def show_engineer_view(db_manager):

    st.subheader("Overview of LINAC Installations")


    all_installations = db_manager.get_all_installations()


    if not all_installations:

        st.info("No installations started yet.")

        return


    installation_df = pd.DataFrame(all_installations, columns=["ID", "Project Title", "Date Started", "Status"])

    st.dataframe(installation_df)


    selected_eng_installation_id = st.selectbox(

        "Select an installation to view details:",

        options=[id for id, _, _, _ in all_installations],

        format_func=lambda x: [title for id, title, _, _ in all_installations if id == x][0]

    )


    if selected_eng_installation_id:

        selected_installation_info = db_manager.get_installation_by_id(selected_eng_installation_id)

        if not selected_installation_info:

            st.error("Installation details not found.")

            return


        st.markdown(f"--- **Details for Installation ID: {selected_installation_info[0]}** ---")

        st.write(f"**Project Title:** {selected_installation_info[1]}")

        st.write(f"**Date Started:** {selected_installation_info[2]}")

        st.write(f"**Current Status:** {selected_installation_info[3]}")


        st.subheader("Installation Steps & Progress")

        steps_data = db_manager.get_steps_for_installation(selected_eng_installation_id)


        if steps_data:

            steps_df = pd.DataFrame(steps_data, columns=["Step", "Completed", "Comments", "Last Updated"])

            steps_df['Completed'] = steps_df['Completed'].apply(lambda x: "Yes" if x else "No")

            st.table(steps_df)


            st.subheader("Associated Photos")

            for step_row in steps_data:

                step_desc = step_row[0]

                # You'll need to re-fetch step_id from the database based on installation_id and step_desc

                # as the steps_data might not contain the step_id directly.

                # It's more efficient if your get_steps_for_installation returned step_id,

                # but for now, this approach works.

                step_id_cursor_result = db_manager.cursor.execute(

                    "SELECT id FROM steps WHERE installation_id = ? AND step_description = ?",

                    (selected_eng_installation_id, step_desc)

                ).fetchone()


                if step_id_cursor_result:

                    step_id_for_photos = step_id_cursor_result[0]

                    st.markdown(f"**Photos for: {step_desc}**")

                    photos_for_step = db_manager.get_photos_for_step(step_id_for_photos)

                    if photos_for_step:

                        # CRUCIAL FIX: Unpack both photo_id and photo_path

                        for photo_id, photo_path in photos_for_step:

                            if os.path.exists(photo_path):

                                st.image(photo_path, width=200)

                            else:

                                st.warning(f"Photo not found on server: {os.path.basename(photo_path)}")

                    else:

                        st.write("No photos for this step.")

                    st.markdown("---")

                else:

                    st.warning(f"Step ID not found for: {step_desc}")


        # Final validation/status update

        new_status = st.selectbox(

            "Update Installation Status:",

            options=["In Progress", "Completed", "Validated"],

            index=["In Progress", "Completed", "Validated"].index(selected_installation_info[3])

        )

        if st.button("Update Status"):

            db_manager.update_installation_status(selected_eng_installation_id, new_status)

            st.success("Installation status updated!")

            st.rerun() # Use st.experimental_rerun() for immediate reload


        # PDF Report Generation

        st.subheader("Generate Report")

        if st.button("Generate PDF Report"):

            pdf_filename = f"LINAC_Report_Installation_{selected_eng_installation_id}.pdf"

            # Ensure generate_report_pdf is correctly imported and accessible

            generated_pdf_path = generate_report_pdf(selected_eng_installation_id, db_manager.conn, pdf_filename)

            if generated_pdf_path:

                with open(generated_pdf_path, "rb") as pdf_file:

                    st.download_button(

                        label="Download PDF Report",

                        data=pdf_file,

                        file_name=pdf_filename,

                        mime="application/pdf"

                    )

                os.remove(generated_pdf_path)

            else:

                st.error("Failed to generate PDF.") 