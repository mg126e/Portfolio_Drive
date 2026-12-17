import cs304dbi as dbi

def get_sid_from_email(conn, email):
    '''Given a user email, it searches and returns the one linked sid with it'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('select sid from student where email = %s', [email])
        return curs.fetchone

def share_to_user(conn, sid, input_id):
    '''Share to a user by adding a row inside the auth_users table linked sid
    with te input_id of item.
    Caller needs to commit()'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            insert into auth_users (sid, input_id)
            values (%s, %s)
            on duplicate key update sid = sid''',
            [sid, input_id])

def clear_editable(conn, sid, input_id):
    '''After sharing to the new user, it clears the editable flag so the non-owner
    cannot edit.
    Caller needs to commit()'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            update input
            set editable = false
            where input_id = %s and sid = %s''',
            [input_id, sid])

def get_item_ownerinfo(conn, input_id, sid):
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select i.sid as owner_sid, i.editable
            from input as i
            where i.input_id = %s
              and (
                  i.sid = %s
                  or exists (
                      select 1 from auth_users as a
                      where a.input_id = i.input_id
                        and a.sid = %s
                  )
              )
        ''', [input_id, sid, sid])
        return curs.fetchone()

def find_shared(conn, sid):
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.input_id, input.title, course.course_code, student.username
            from auth_users
                inner join input on auth_users.input_id = input.input_id
                inner join student on input.sid = student.sid
                left join course on input.course_id = course.course_id 
            where auth_users.sid = %s
            order by input.updated_at desc''', 
            [sid])
        return curs.fetchall()