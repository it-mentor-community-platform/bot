CREATE TABLE "Project_review_prices" (
    id serial  PRIMARY KEY,
    project_name varchar NOT NULL,
    language varchar NOT NULL,
    mentor_telegram_username varchar NOT NULL,
    mentor_name varchar NOT NULL,
    price varchar NOT NULL
);
