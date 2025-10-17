import os
import duckdb
import pandas as pd
from datetime import date, timedelta, datetime, time
import random
import xml.etree.ElementTree as ET

# Path for the database - use local directory for Windows, Docker volume path for containers
if os.name == 'nt':  # Windows
    DB_PATH = os.path.join(os.path.dirname(__file__), "digital_twin.duckdb")
else:  # Linux/Docker
    DB_PATH = "/data/digital_twin.duckdb"

# Removed GPX parsing functions - we'll generate fake data instead

def parse_sleep_data_from_xml(xml_path):
    """Parse sleep data from Apple Health export XML"""
    try:
        tree = ET.parse(xml_path)
        root = tree.getroot()
        
        sleep_records = []
        
        # Find all sleep analysis records
        for record in root.findall(".//Record[@type='HKCategoryTypeIdentifierSleepAnalysis']"):
            start_date_str = record.get('startDate')
            end_date_str = record.get('endDate')
            
            # Parse dates
            start_date = datetime.fromisoformat(start_date_str.replace(' +0100', '').replace(' +0000', ''))
            end_date = datetime.fromisoformat(end_date_str.replace(' +0100', '').replace(' +0000', ''))
            
            # Calculate sleep duration in hours
            duration_hours = (end_date - start_date).total_seconds() / 3600
            
            sleep_records.append({
                'date': start_date.date(),
                'bedtime': start_date.time(),
                'wake_time': end_date.time(),
                'duration_hours': round(duration_hours, 1)
            })
        
        return sleep_records
    except Exception as e:
        print(f"Error parsing sleep data: {e}")
        return []

def generate_fake_sleep_for_user(user_name, start_date, end_date):
    """Generate fake sleep data for a specific user over a date range"""
    user_sleep = []
    
    # User-specific sleep patterns
    user_sleep_profiles = {
        "joao": {
            "avg_bedtime": time(23, 15),  # 11:15 PM
            "avg_duration": 7.5,          # 7.5 hours
            "bedtime_variance": 45,       # ±45 minutes
            "duration_variance": 1.0      # ±1 hour
        },
        "luis": {
            "avg_bedtime": time(22, 30),  # 10:30 PM - early sleeper
            "avg_duration": 8.0,          # 8 hours
            "bedtime_variance": 30,       # ±30 minutes
            "duration_variance": 0.8      # ±48 minutes
        },
        "mafalda": {
            "avg_bedtime": time(23, 45),  # 11:45 PM
            "avg_duration": 7.8,          # 7.8 hours
            "bedtime_variance": 60,       # ±60 minutes (more variable)
            "duration_variance": 1.2      # ±1.2 hours
        },
        "ruben": {
            "avg_bedtime": time(0, 30),   # 12:30 AM - night owl
            "avg_duration": 7.2,          # 7.2 hours
            "bedtime_variance": 90,       # ±90 minutes (very variable)
            "duration_variance": 1.5      # ±1.5 hours
        }
    }
    
    profile = user_sleep_profiles.get(user_name, user_sleep_profiles["joao"])
    
    current_date = start_date
    while current_date <= end_date:
        # Generate bedtime with variation
        base_bedtime_minutes = profile["avg_bedtime"].hour * 60 + profile["avg_bedtime"].minute
        bedtime_variation = random.randint(-profile["bedtime_variance"], profile["bedtime_variance"])
        actual_bedtime_minutes = base_bedtime_minutes + bedtime_variation
        
        # Handle day overflow for late bedtimes
        if actual_bedtime_minutes >= 24 * 60:
            actual_bedtime_minutes -= 24 * 60
        elif actual_bedtime_minutes < 0:
            actual_bedtime_minutes += 24 * 60
            
        bedtime_hour = actual_bedtime_minutes // 60
        bedtime_minute = actual_bedtime_minutes % 60
        bedtime = time(bedtime_hour, bedtime_minute)
        
        # Generate sleep duration with variation
        duration_variation = random.uniform(-profile["duration_variance"], profile["duration_variance"])
        sleep_duration = max(5.0, profile["avg_duration"] + duration_variation)  # Minimum 5 hours
        
        # Calculate wake time
        wake_time_minutes = actual_bedtime_minutes + int(sleep_duration * 60)
        if wake_time_minutes >= 24 * 60:
            wake_time_minutes -= 24 * 60
            
        wake_hour = wake_time_minutes // 60
        wake_minute = wake_time_minutes % 60
        wake_time = time(wake_hour, wake_minute)
        
        user_sleep.append({
            "user_name": user_name,
            "date": current_date,
            "bedtime": bedtime,
            "wake_time": wake_time,
            "duration_hours": round(sleep_duration, 1)
        })
        
        current_date += timedelta(days=1)
    
    return user_sleep

def generate_fake_workouts_for_user(user_name, start_date, end_date):
    """Generate fake workout data for a specific user over a date range"""
    user_workouts = []
    
    # User-specific workout preferences and performance levels
    user_profiles = {
        "joao": {
            "workout_types": ["Running", "Cycling", "Walking"],
            "weekly_frequency": 3,  # workouts per week on average
            "avg_duration": 35,     # minutes
            "avg_distance": 4.5,    # km for running
            "performance_level": "intermediate"
        },
        "luis": {
            "workout_types": ["Running", "Swimming", "Cycling"],
            "weekly_frequency": 4,
            "avg_duration": 45,
            "avg_distance": 6.2,
            "performance_level": "advanced"
        },
        "mafalda": {
            "workout_types": ["Running", "Yoga", "Walking", "Swimming"],
            "weekly_frequency": 5,
            "avg_duration": 40,
            "avg_distance": 5.8,
            "performance_level": "advanced"
        },
        "ruben": {
            "workout_types": ["Walking", "Running", "Cycling"],
            "weekly_frequency": 2,
            "avg_duration": 25,
            "avg_distance": 3.2,
            "performance_level": "beginner"
        }
    }
    
    profile = user_profiles.get(user_name, user_profiles["joao"])
    
    # Generate workouts over the date range
    current_date = start_date
    while current_date <= end_date:
        # Decide if user works out this day (based on weekly frequency)
        weekly_prob = profile["weekly_frequency"] / 7.0
        if random.random() < weekly_prob:
            # Choose workout type
            workout_type = random.choice(profile["workout_types"])
            
            # Generate workout metrics based on type and user profile
            if workout_type == "Running":
                base_duration = profile["avg_duration"]
                base_distance = profile["avg_distance"]
                
                # Add realistic variation (±30% for duration, ±40% for distance)
                duration = round(base_duration * random.uniform(0.7, 1.3), 1)
                distance = round(base_distance * random.uniform(0.6, 1.4), 2)
                
            elif workout_type == "Cycling":
                # Cycling is typically longer and covers more distance
                duration = round(profile["avg_duration"] * random.uniform(1.2, 2.0), 1)
                distance = round(profile["avg_distance"] * random.uniform(2.5, 4.0), 2)
                
            elif workout_type == "Swimming":
                # Swimming is typically shorter distance, similar duration
                duration = round(profile["avg_duration"] * random.uniform(0.8, 1.2), 1)
                distance = round(profile["avg_distance"] * random.uniform(0.2, 0.4), 2)  # Much shorter distances
                
            elif workout_type == "Walking":
                # Walking is typically longer duration, moderate distance
                duration = round(profile["avg_duration"] * random.uniform(1.0, 1.8), 1)
                distance = round(profile["avg_distance"] * random.uniform(0.7, 1.2), 2)
                
            elif workout_type == "Yoga":
                # Yoga has no distance, typically 30-90 minutes
                duration = round(random.uniform(30, 90), 1)
                distance = 0.0
                
            else:
                # Default workout
                duration = round(profile["avg_duration"] * random.uniform(0.8, 1.2), 1)
                distance = round(profile["avg_distance"] * random.uniform(0.8, 1.2), 2)
            
            # Generate workout names
            workout_names = {
                "Running": ["Morning Run", "Evening Jog", "Park Run", "Trail Run", "Speed Work"],
                "Cycling": ["Bike Ride", "Road Cycling", "Mountain Bike", "City Cycle", "Long Ride"],
                "Walking": ["Evening Walk", "Nature Walk", "City Walk", "Dog Walk", "Leisure Walk"],
                "Swimming": ["Pool Swim", "Lap Swimming", "Open Water", "Training Swim", "Recovery Swim"],
                "Yoga": ["Yoga Session", "Morning Yoga", "Evening Yoga", "Vinyasa Flow", "Restorative Yoga"]
            }
            
            workout_name = random.choice(workout_names.get(workout_type, ["Workout"]))
            
            user_workouts.append({
                "user_name": user_name,
                "date": current_date,
                "type": workout_type,
                "duration_minutes": duration,
                "distance_km": distance,
                "name": workout_name
            })
        
        current_date += timedelta(days=1)
    
    return user_workouts

def main():
    if not os.path.exists(DB_PATH):
        print("Creating DuckDB database...")
        create_new_db = True
    else:
        print("Database exists. Recreating with workout data...")
        create_new_db = True
        # Remove existing database to recreate with workout support
        os.remove(DB_PATH)

    # Users from the chatbot profiles
    users = ["joao", "luis", "mafalda", "ruben"]
    
    # Generate 6 months of mock health data for each user
    start_date = date.today() - timedelta(days=180)
    dates = [start_date + timedelta(days=i) for i in range(181)]

    health_data = []
    import random
    
    # Set different base values for each user to make them unique
    # Realistic resting heart rates: typically 50-80 bpm for healthy adults
    user_profiles = {
        "joao": {"hr_base": 62, "steps_base": 8000, "spo2_base": 97},
        "luis": {"hr_base": 68, "steps_base": 10000, "spo2_base": 98},
        "mafalda": {"hr_base": 55, "steps_base": 12000, "spo2_base": 97},
        "ruben": {"hr_base": 71, "steps_base": 7000, "spo2_base": 96}
    }
    
    for user in users:
        profile = user_profiles[user]
        for d in dates:
            health_data.append({
                "user_name": user,
                "day": d,
                "resting_hr": random.randint(profile["hr_base"] - 5, profile["hr_base"] + 5),  # ±5 bpm variation
                "steps": random.randint(profile["steps_base"] - 3000, profile["steps_base"] + 5000),
                "spo2": random.randint(profile["spo2_base"] - 2, profile["spo2_base"] + 2)
            })

    # Generate fake workout data for all users (no need to parse GPX files anymore)
    print("Generating fake workout data for all users...")
    
    # Create user-specific workout data over the same 6-month period
    workout_start_date = start_date
    workout_end_date = date.today()
    
    all_workouts = []
    for user in users:
        user_workouts = generate_fake_workouts_for_user(user, workout_start_date, workout_end_date)
        all_workouts.extend(user_workouts)
    
    print(f"Generated {len(all_workouts)} total user workouts")

    # Generate fake sleep data for all users
    print("Generating fake sleep data for all users...")
    
    all_sleep = []
    for user in users:
        user_sleep = generate_fake_sleep_for_user(user, start_date, workout_end_date)
        all_sleep.extend(user_sleep)
    
    print(f"Generated {len(all_sleep)} total sleep records")

    # Merge sleep data into health data
    # Create a combined dataframe with health and sleep data
    combined_data = []
    
    # Convert lists to dataframes for easier merging
    health_df = pd.DataFrame(health_data)
    sleep_df = pd.DataFrame(all_sleep)
    
    # Merge health and sleep data by user and date
    for _, health_row in health_df.iterrows():
        user = health_row['user_name']
        day = health_row['day']
        
        # Find corresponding sleep data
        sleep_row = sleep_df[(sleep_df['user_name'] == user) & (sleep_df['date'] == day)]
        
        combined_row = {
            'user_name': user,
            'day': day,
            'resting_hr': health_row['resting_hr'],
            'steps': health_row['steps'],
            'spo2': health_row['spo2'],
            'bedtime': sleep_row.iloc[0]['bedtime'] if len(sleep_row) > 0 else None,
            'wake_time': sleep_row.iloc[0]['wake_time'] if len(sleep_row) > 0 else None,
            'sleep_duration_hours': sleep_row.iloc[0]['duration_hours'] if len(sleep_row) > 0 else None
        }
        combined_data.append(combined_row)
    
    # Create DataFrames
    combined_df = pd.DataFrame(combined_data)
    workouts_df = pd.DataFrame(all_workouts)

    # Connect to DuckDB and create tables
    conn = duckdb.connect(DB_PATH)
    
    # Create comprehensive daily health summary table with sleep data
    conn.execute("""
        CREATE TABLE daily_health_summary (
            user_name VARCHAR,
            day DATE,
            resting_hr DOUBLE,
            steps DOUBLE,
            spo2 DOUBLE,
            bedtime TIME,
            wake_time TIME,
            sleep_duration_hours DOUBLE
        )
    """)
    
    # Create workouts table (kept separate since multiple workouts per day possible)
    conn.execute("""
        CREATE TABLE workouts (
            user_name VARCHAR,
            date DATE,
            type VARCHAR,
            duration_minutes DOUBLE,
            distance_km DOUBLE,
            name VARCHAR
        )
    """)
    
    # Insert data
    conn.register("combined_df", combined_df)
    conn.execute("INSERT INTO daily_health_summary SELECT * FROM combined_df")
    
    if not workouts_df.empty:
        conn.register("workouts_df", workouts_df)
        conn.execute("INSERT INTO workouts SELECT * FROM workouts_df")
    
    conn.close()
    print(f"Database created successfully with comprehensive health data for {len(users)} users and {len(all_workouts)} workouts!")
    print("Daily health summary now includes: resting HR, steps, SpO2, and sleep data (bedtime, wake time, duration)")

if __name__ == "__main__":
    main()