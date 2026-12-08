-- this sql alters the course table we created at first to add a duplicate key constraint
-- to prevent race conditions/not thread-safe conditions to happen.

-- get_or_create_course() in file_upload.py
alter table course
    drop index institution,
    add constraint uq_course_institution_code unique (institution, course_code);

-- each email can belong to only one student account
alter table student
    add constraint uq_student_email unique (email);

-- each combination of student ID and tag name must be unique
alter table tag
    add constraint uq_tag_owner_name unique (sid, name);