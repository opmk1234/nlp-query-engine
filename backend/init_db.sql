-- init_db.sql
DROP TABLE IF EXISTS employees;
DROP TABLE IF EXISTS departments;

CREATE TABLE departments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL
);

CREATE TABLE employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    salary INTEGER,
    department_id INTEGER,
    FOREIGN KEY (department_id) REFERENCES departments(id)
);

-- Insert some demo data
INSERT INTO departments (name) VALUES
('Engineering'),
('HR'),
('Finance');

INSERT INTO employees (name, salary, department_id) VALUES
('Karan', 60000, 1),
('Mia', 70000, 1),
('priyanshul', 45000, 2),
('Emily', 80000, 3);
