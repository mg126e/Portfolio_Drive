-- this sql alters the course table we created at first to add a duplicate key constraint
-- to prevent race conditions/not thread-safe conditions to happen with the function
-- get_or_create_course() in file_upload.py

alter table course
    drop index institution,
    add constraint uq_course_institution_code unique (institution, course_code);