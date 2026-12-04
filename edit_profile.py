'''helper functions for editing profiles '''

def get_profile(conn, curs, sid):
    '''Gets a student majors and institution.'''
    curs.execute('''
            SELECT major1, major2, institution
            FROM student WHERE sid = %s''',
            [sid])
    return curs.fetchone()

def update_profile(conn, curs, sid, major1, major2, institution):
    '''Updates a student majors and institution.'''
    curs.execute('''
            UPDATE student
            SET major1 = %s, major2 = %s, institution = %s
            WHERE sid = %s''',
            [major1, major2, institution, sid])
    conn.commit()

def get_student_info(curs, username, sid):
    sql = '''SELECT username, email, institution, graduation_year, major1, major2 FROM student WHERE sid = %s'''
    curs.execute(sql, [sid])
    row = curs.fetchone()
    # to ensure sql error is handled if sid is not valid
    if row is None:
        flash('user not found')
        return (False, None)
    else:
        return (True, row)
        