-- Run in the Supabase SQL editor (the API also auto-creates these on startup).

CREATE TABLE advisors (
	id SERIAL NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	email VARCHAR(255) NOT NULL, 
	states JSON NOT NULL, 
	specializations JSON NOT NULL, 
	max_capacity INTEGER NOT NULL, 
	is_active BOOLEAN NOT NULL, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (email)
);

CREATE TABLE leads (
	id SERIAL NOT NULL, 
	name VARCHAR(120) NOT NULL, 
	email VARCHAR(255) NOT NULL, 
	phone VARCHAR(30), 
	state VARCHAR(2) NOT NULL, 
	product_interest VARCHAR(60) NOT NULL, 
	status VARCHAR(20) NOT NULL, 
	notes TEXT, 
	created_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	updated_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id)
);

CREATE TABLE assignment_history (
	id SERIAL NOT NULL, 
	lead_id INTEGER NOT NULL, 
	from_advisor_id INTEGER, 
	to_advisor_id INTEGER NOT NULL, 
	method VARCHAR(20) NOT NULL, 
	reason TEXT NOT NULL, 
	changed_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	FOREIGN KEY(lead_id) REFERENCES leads (id), 
	FOREIGN KEY(from_advisor_id) REFERENCES advisors (id), 
	FOREIGN KEY(to_advisor_id) REFERENCES advisors (id)
);

CREATE TABLE assignments (
	id SERIAL NOT NULL, 
	lead_id INTEGER NOT NULL, 
	advisor_id INTEGER NOT NULL, 
	method VARCHAR(20) NOT NULL, 
	reason TEXT NOT NULL, 
	assigned_at TIMESTAMP WITH TIME ZONE NOT NULL, 
	PRIMARY KEY (id), 
	UNIQUE (lead_id), 
	FOREIGN KEY(lead_id) REFERENCES leads (id), 
	FOREIGN KEY(advisor_id) REFERENCES advisors (id)
);

