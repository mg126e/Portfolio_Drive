'''
Helper functinos for sharing items.
This version of sharing marks the item as public and readable for all users instead of a small group of users
'''

import cs304dbi as dbi

def get_item_ownerinfo(conn, input_id, sid):
    '''Retrieves user and permission information for an input_id'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select sid as owner_sid, permission
            from input
            where input_id = %s and 
                (sid = %s or permission = 'public')''',
            [input_id, sid])
        return curs.fetchone()

def tag_is_public(conn, tag_id):
    '''Check whether a tag belongs to any public item.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select 1
            from input_to_tag
                inner join input using (input_id)
            where input_to_tag.tag_id = %s
              and input.permission = 'public'
            limit 1
        ''', [tag_id])
        return curs.fetchone() is not None

def lock_owner(conn, sid):
    '''prevents concurrent actions of sharing and editing by users.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('select sid from student where sid = %s for update', [sid])
        owner = curs.fetchone()
        if owner is None:
            abort(401)

def update_perm(conn, sid, input_id):
    '''Share the item by updating the input permission field inside the input table to public.
    Caller needs to commit()'''
    with dbi.dict_cursor(conn) as curs:
        #first check it is exists
        curs.execute('''
            select input_id from input
            where input_id = %s and sid = %s
        ''', [input_id, sid])
        if curs.fetchone() is None:
            abort(404)
        #if paasses the check, actually update
        curs.execute('''
            update input
            set permission = 'public'
            where input_id = %s and sid = %s
        ''', [input_id, sid])

def find_shared(conn):
    '''Get all public items.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.input_id, input.title, course.course_code, student.username
            from input
                inner join student using (sid)
                left join course using (course_id)
            where input.permission = 'public'
            order by input.updated_at desc''')
        return curs.fetchall()