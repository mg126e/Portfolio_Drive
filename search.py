import cs304dbi as dbi

def get_input_from_tag(conn, sid, tag):
    '''Get the user's inputs that have the specified tag.
    Takes in a database connection, student/user id, and tag name.
    Returns a list of dictionaries with input title, id, course code,
    and updated_at.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.title, input.input_id, course.course_code, input.updated_at
            from input_to_tag
                inner join input USING (input_id)
                inner join tag USING (tag_id)
                left join course USING (course_id)
            where input.sid = %s and tag.sid = %s and tag.name = %s
            order by input.updated_at desc''',
            [sid, sid, tag])
        return curs.fetchall()

def get_input_from_title(conn, sid, title):
    '''Get the user's input whose titles contain the search text.
    Takes in a database connection, student/user if, and input title.
    Returns a list of dictionaries with input title, id, course code,
    and updated_at'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.input_id, input.title, course.course_code, input.updated_at
            from input
                left join course USING (course_id)
            where input.sid = %s and input.title LIKE %s
            order by input.updated_at desc''',
            [sid, '%' + title + '%'])
        return curs.fetchall()
    
def get_this_user_tag(conn, sid):
    '''Get all the tags owned by a user.
    Takes in a database connectino and a student id.
    Returns a list of disctionaries with tag id, name, and description(if any)'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select tag_id, name, description
            from tag
            where sid = %s''',
            [sid])
        return curs.fetchall()

def get_object_from_input(conn, sid, input_id):
    '''Get a specific input.
    Takes in a database connection, student id, and an input id.
    Returns one dictionary with input id, course code, title, document, and updated time.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.input_id, course.course_code, input.title,
                input.document, input.updated_at
            from input
                left join course USING (course_id)
            where input.sid = %s and input.input_id = %s''', 
            [sid, input_id])
        return curs.fetchone()

def get_tags_from_input(conn, sid, input_id):
    '''Get tags related to a specific input.
    Takes in a database connection, student id, and an input id.
    Returns a list of dictionaries with tag id, name, and descriptions(if any).'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select tag.tag_id, tag.name, tag.description
            from tag
                join input_to_tag using (tag_id)
            where input_to_tag.input_id = %s
              and tag.sid = %s
            order by tag.name''', 
            [input_id, sid])
        return curs.fetchall()

def get_uploadedfile_from_input(conn, input_id):
    '''Get the attachment record for an input.
    Takes in a database connection and a input id 
        (no need for student id because previous query checked for sid with input_id).
    Returns a dictionary containing file id, original filename, and file size.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select file_id, original_filename, file_size
            from file_attachment
            where input_id = %s''',
            [input_id])
        return curs.fetchone()
