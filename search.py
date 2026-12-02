import cs304dbi as dbi

def get_input_from_tag(conn, sid, tag):
    '''Returns all the file objects that matches the given tag name'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.title, input.input_id, input.course_id, input.updated_at
            from input_to_tag
                inner join input using (input_id)
                inner join tag using (tag_id)
            where input.sid = %s and tag.sid = %s and tag.name = %s
            order by input.updated_at desc''',
            [sid, sid, tag])
        return curs.fetchall()

def get_input_from_title(conn, sid, title):
    '''Returns all the file objects that matches the given title'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.input_id, input.title, input.course_id, input.updated_at
            from input
            where sid = %s and title like %s
            order by updated_at desc''',
            [sid, '%' + title + '%'])
        return curs.fetchall()
    
def get_this_user_tag(conn, sid):
    '''Returns all the tags(id, name, descriptions) given a user'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select tag_id, name, description
            from tag
            where sid = %s''',
            [sid])
        return curs.fetchall()
    
def get_object_from_input(conn, sid, input_id):
    '''Returns the information assocated with an input given the input_id'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.course_id, input.title, input.document, input.updated_at,
                tag.name, tag.descrition
            from input_to_tag
                inner join input using (input_id)
                inner join tag using (tag_id)
            where input.sid = %s amd input.input_id = %s and tag.sid = %s and tag.input_id = %s''',
            [sid, input_id, sid, input_id])
        return curs.fetchall()

def get_uploadedfile_from_input(conn, sid, input_id):
    '''Returns the file uploaded(if any) assocated with an input given the input_id'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select 
            from file_attachment
            where input.sid = %s and tag.sid = %s''',
            [sid, sid])
        return curs.fetchone()
    
