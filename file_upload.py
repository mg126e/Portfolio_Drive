'''Helpers for saving uploaded files and creating item records.'''

import os
import secrets
from werkzeug.utils import secure_filename
import cs304dbi as dbi

def save_file(f, upload_folder):
    '''Save an uploaded file using a generated name.
    Returns a tuple of its original and stored filenames.'''
    original_name = secure_filename(f.filename)
    # random stored name so that two items with the same file name don't collide
    stored_name = secrets.token_hex(8) + os.path.splitext(original_name)[1].lower()
    os.makedirs(upload_folder, exist_ok=True) # create uploads/ if it's missing
    f.save(os.path.join(upload_folder, stored_name))

    return original_name, stored_name

def get_or_create_course(conn, sid, course_number):
    '''Finds the course at the student's institution or creates it.
    Returns the found or created course id.
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('select institution from student where sid = %s', [sid])
        student = curs.fetchone()
        if student is None:
            raise ValueError('Student does not exist')

        institution = student['institution']
        course_code = course_number.strip().upper()

        # Solved thread safe problem using Insert ... on duplicate key update
        curs.execute('''
            insert into course (course_code, course_name, institution)
            values (%s, %s, %s)
            on duplicate key update course_id = LAST_INSERT_ID(course_id)''',
            [course_code, course_code, institution])

        return curs.lastrowid

def add_course_membership(conn, sid, course_id, term):
    '''Records a student's course and term. 
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            insert into course_membership(sid, course_id, role, term)
            values (%s, %s, 'student', %s)
            on duplicate key update membership_id = membership_id''',
            [sid, course_id, term])

def create_item(conn, sid, course_id, name, text_content):
    '''Creates an input object for a student.
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            insert into input(sid, course_id, title, document, created_at, updated_at)
            values (%s, %s, %s, %s, now(), now())''',
            [sid, course_id, name, text_content or None])
        return curs.lastrowid

def add_file_attachment(
    conn, input_id, original_name, stored_name, content_type, upload_folder):
    '''Saves the uploaded file's information to file_attachment. Returns nothing.
    *Caller expected to commit().'''

    file_size = os.path.getsize(os.path.join(upload_folder, stored_name))
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            insert into file_attachment(input_id, original_filename, storage_key, content_type, file_size, time_uploaded)
            values (%s, %s, %s, %s, %s, now())''',
            [input_id, original_name[:100], stored_name, content_type, file_size])
    return

def add_tags(conn, sid, input_id, tags):
    '''Finds or creates the student's tags and link them to an input. 
    Each tag is linked to the input through input_to_tag.
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        for tag in tags:
            curs.execute('select tag_id from tag where sid = %s and name = %s',
                [sid, tag])
            row = curs.fetchone()

            if row:
                tag_id = row['tag_id']
            else:
                curs.execute('insert into tag(sid, name) values (%s, %s)',
                    [sid, tag])
                tag_id = curs.lastrowid

            # link the tag to the item through input_to_tag
            curs.execute('insert into input_to_tag(input_id, tag_id) values (%s, %s)',
                [input_id, tag_id])

def parse_tags(raw):
    '''Turns a comma-separated string of tags into a sorted list. Tags are
    stripped, lowercased, and duplications are removed (a set holds each value once)'''
    return sorted({t.strip().lower() for t in raw.split(',') if t.strip()})

def update_item_tags(conn, sid, input_id, new_tags):
    '''Makes an item's tags match new_tags. tags that are no longer listed are 
    unlinked and the tag itself stays in the tag table so other items keep it. Tags
    that are listed but new to the item are linked and created if the student has never
    used that name. Caller expected to commit()'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select tag.tag_id, tag.name
            from input_to_tag
                inner join tag using (tag_id)
            where input_to_tag.input_id = %s and tag.sid = %s''',
            [input_id, sid])
        current = {row['name'].lower():row['tag_id'] for row in curs.fetchall()}

        #unlinking tags the user removed from the field
        for name, tag_id in current.items():
            if name not in new_tags:
                curs.execute('''delete from input_to_tag 
                    where input_id = %s and tag_id = %s''',
                    [input_id, tag_id])

        #linking the tags that are new to the item
        to_add = [t for t in new_tags if t not in current]
        if to_add:
            add_tags(conn, sid, input_id, to_add)

def update_item(conn, sid, input_id, course_id, name, text_content):
    '''Updates an item's title and text. Only updates if the item belongs to sid.
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            update input
            set course_id = %s, title = %s, document = %s, updated_at = now()
            where input_id = %s and sid = %s''',
            [course_id, name, text_content or None, input_id, sid])

def delete_file_attachment(conn, input_id):
    '''Deletes an item's attachment record. The file on disk is not touched.
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('delete from file_attachment where input_id = %s', [input_id])

def remove_stored_file(upload_folder, stored_name):
    '''Deletes a file from the uploads folder if it exists. Returns nothing'''
    try:
        os.remove(os.path.join(upload_folder, stored_name))
    except FileNotFoundError:
        pass

def delete_project(conn, sid, input_id):
    '''Deletes an item and its attachment record. The file on disk is not touched.
    *Caller expected to commit().'''
    with dbi.dict_cursor(conn) as curs:
        
        curs.execute('''select t.tag_id, t.name from input_to_tag it join tag t on it.tag_id = t.tag_id
                where it.input_id = %s and t.sid = %s''', [input_id, sid])
        tags = curs.fetchall()
        
        curs.execute('''delete from input_to_tag where input_id in
                        (select input_id from input
                         where input_id = %s and sid = %s)''', [input_id, sid])
        curs.execute('''delete from file_attachment where input_id in 
                        (select input_id from input
                        where input_id = %s and sid = %s)''',[input_id, sid])
        curs.execute('delete from input where input_id = %s and sid = %s', [input_id, sid])
        
        return tags


    