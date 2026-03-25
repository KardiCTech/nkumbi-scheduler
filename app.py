import streamlit as st
import pandas as pd
import random

# 1. THE DATABASE: Define the School's Constraints
TEACHER_SPECIALTIES = {
    "Soneka": ["Mathematics", "Statistics"],
    "Thandiwe": ["English", "Social Studies"],
    "Rayton": ["Science", "Biology"],
    "Erick": ["Geography", "History"],
    "Kadimba": ["Art & Design", "Graphic Design"]
}

# Subjects that usually need two periods back-to-back (Double Periods)
DOUBLE_PERIOD_SUBJECTS = ["Art & Design", "Science", "Graphic Design"]

CLASSES = ["Form 2A", "Form 2B", "Form 3A", "Form 3B"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
PERIODS = ["P1 (08:00)", "P2 (09:00)", "P3 (10:00)", "P4 (11:00)", "P5 (12:00)"]

st.set_page_config(page_title="Nkumbi Pro Scheduler", page_icon="🇿🇲")
st.title("🇿🇲 Nkumbi Secondary: Pro Timetable Generator")
st.info("Status: Specialist Logic Active | Double Period Support Enabled")

def generate_pro_timetable():
    schedule = []
    teacher_busy = set()
    class_busy = set()

    for day in DAYS:
        for class_name in CLASSES:
            # We iterate through periods manually to handle "Double Periods"
            p_idx = 0
            while p_idx < len(PERIODS):
                period = PERIODS[p_idx]
               
                # Check if this class is already busy (e.g., from a double period assigned earlier)
                if (day, period, class_name) in class_busy:
                    p_idx += 1
                    continue

                # Pick a random subject
                subject = random.choice(list(sum(TEACHER_SPECIALTIES.values(), [])))
               
                # Find a teacher who can teach it
                qualified = [t for t, subs in TEACHER_SPECIALTIES.items() if subject in subs]
                if not qualified:
                    p_idx += 1
                    continue
               
                teacher = random.choice(qualified)
               
                # Check for Double Period requirement
                is_double = subject in DOUBLE_PERIOD_SUBJECTS and p_idx < len(PERIODS) - 1
               
                # Logic to check if teacher/class are free for ONE or TWO periods
                can_assign = (day, period, teacher) not in teacher_busy and (day, period, class_name) not in class_busy
                if is_double:
                    next_period = PERIODS[p_idx + 1]
                    can_assign = can_assign and (day, next_period, teacher) not in teacher_busy and (day, next_period, class_name) not in class_busy

                if can_assign:
                    # Assign the first period
                    schedule.append({"Day": day, "Period": period, "Class": class_name, "Subject": subject, "Teacher": teacher})
                    teacher_busy.add((day, period, teacher))
                    class_busy.add((day, period, class_name))
                   
                    if is_double:
                        # Assign the second period
                        schedule.append({"Day": day, "Period": next_period, "Class": class_name, "Subject": subject, "Teacher": teacher})
                        teacher_busy.add((day, next_period, teacher))
                        class_busy.add((day, next_period, class_name))
                        p_idx += 2 # Skip the next period because we just filled it
                    else:
                        p_idx += 1
                else:
                    p_idx += 1 # Try next period if clash found
   
    return pd.DataFrame(schedule)

# UI Elements
if st.button("Generate Clash-Free Master Schedule"):
    df = generate_pro_timetable()
    df = df.sort_values(by=["Day", "Period", "Class"])
   
    st.success("✅ Success! No teachers or classes are double-booked.")
   
    # Filter by Teacher (Very helpful for Soneka to send to individuals)
    teacher_filter = st.selectbox("View individual schedule for:", ["All"] + list(TEACHER_SPECIALTIES.keys()))
    if teacher_filter != "All":
        display_df = df[df["Teacher"] == teacher_filter]
    else:
        display_df = df

    st.dataframe(display_df, use_container_width=True)

    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button("Download Full CSV for Printing", csv, "Nkumbi_Master_Final.csv", "text/csv")