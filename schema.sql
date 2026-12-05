CREATE DATABASE IF NOT EXISTS stresstrack
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE stresstrack;

CREATE TABLE IF NOT EXISTS users (
  id            INT AUTO_INCREMENT PRIMARY KEY,
  username      VARCHAR(50)  NOT NULL UNIQUE,
  email         VARCHAR(100) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  created_at    TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stress_records (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  user_id      INT NOT NULL,
  record_date  DATE NOT NULL,
  stress_level TINYINT NOT NULL,
  mood         VARCHAR(20) NOT NULL,
  sleep_hours  DECIMAL(3,1) NOT NULL,
  notes        TEXT,
  created_at   TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT chk_level CHECK (stress_level BETWEEN 1 AND 10),
  CONSTRAINT chk_sleep CHECK (sleep_hours BETWEEN 0 AND 24),
  UNIQUE KEY one_record_per_day (user_id, record_date),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS stress_triggers (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  record_id    INT NOT NULL,
  trigger_name VARCHAR(50) NOT NULL,
  FOREIGN KEY (record_id) REFERENCES stress_records(id) ON DELETE CASCADE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS recommendations (
  id           INT AUTO_INCREMENT PRIMARY KEY,
  title        VARCHAR(100) NOT NULL UNIQUE,
  description  TEXT NOT NULL,
  category     VARCHAR(30) NOT NULL,
  min_level    TINYINT NOT NULL,
  max_level    TINYINT NOT NULL,
  trigger_name VARCHAR(50) NULL,
  duration_min TINYINT NOT NULL
) ENGINE=InnoDB;

INSERT IGNORE INTO recommendations
  (title, description, category, min_level, max_level, trigger_name, duration_min) VALUES
('Box breathing', 'Breathe in 4s, hold 4s, out 4s, hold 4s. Repeat for 5 minutes.', 'Breathing', 4, 10, NULL, 5),
('Progressive muscle relaxation', 'Tense then release each muscle group from feet to head.', 'Relaxation', 5, 10, NULL, 15),
('10-minute walk', 'Walk outside at an easy pace without your phone.', 'Exercise', 1, 6, NULL, 10),
('Wind-down routine', 'Screens off 30 minutes before bed, dim the lights, stretch gently.', 'Sleep', 3, 10, 'Sleep', 30),
('Study break timer', 'Study 25 minutes, then rest 5 minutes. Repeat.', 'Study', 3, 8, 'Exams', 25),
('Task list reset', 'Write all tasks, pick the top 3, postpone the rest.', 'Planning', 4, 9, 'Workload', 10),
('Talk to someone', 'Call or message a friend or family member you trust.', 'Social', 3, 10, 'Family', 15),
('Gratitude journal', 'Write three good things from today.', 'Mindfulness', 1, 5, NULL, 5);