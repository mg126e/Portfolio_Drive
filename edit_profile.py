'''helper functions for editing profiles '''

def get_profile(conn, curs, sid):
    '''Gets a student majors and institution. Returns if the profile exists, 
    the majors (major1, major2) and the row of student information. Majors 1 and 2 are returned as
    a tuple to easily check if there is more than one major without returning additional information.'''
    curs.execute('''
            SELECT major1, major2, institution, graduation_year
            FROM student WHERE sid = %s''',
            [sid])
    row = curs.fetchone()
    if row is None:
        flash('user not found')
        return False, None, None
    else:
        major1 = row['major1']
        major2 = row['major2']
        if major1 == None or major1 == "none":
            major1 = ''
        if major2 is None or major2 == "none":
            major2 = ''
        if row['graduation_year'] is None:
            row['graduation_year'] = ''
        return True, (major1, major2), row

def update_profile(conn, curs, sid, major1, major2, institution, graduation_year):
    '''Updates a student majors and institution.'''
    if major1 == '':
        major1 = None
    if major2 == '':
        major2 = None
    if graduation_year == '':
        graduation_year = None
    curs.execute('''
            UPDATE student
            SET major1 = %s, major2 = %s, institution = %s, graduation_year = %s
            WHERE sid = %s''',
            [major1, major2, institution, graduation_year, sid])
    conn.commit()

def get_student_info(curs, sid):
    '''Given a student id, get the student object. Returns tuple of (True, row) if the student exists, or (False, None) if not.'''
    sql = '''SELECT username, email, institution, graduation_year, major1, major2 FROM student WHERE sid = %s'''
    curs.execute(sql, [sid])
    row = curs.fetchone()
    # to ensure sql error is handled if sid is not valid
    if row is None:
        flash('user not found')
        return (False, None)
    else:
        return (True, row)
        