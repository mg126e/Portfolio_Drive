'''Helpers for retrieving a user's projects and tags for the home page.'''

def get_all_projects(curs, sid):
    '''Gets all projects from the database for user.
    Returns the input title, course code'''
    curs.execute('''
        SELECT input.input_id, input.title, course.course_code
        FROM input
        LEFT JOIN course USING (course_id)
        WHERE input.sid = %s
    ''', [sid])
    return curs.fetchall()

def get_all_tags(curs, sid):
    '''Gets all tags from the database for user.
    Returns tag name and description(if any).'''
    curs.execute('''
        SELECT name, description
        FROM tag
        WHERE sid = %s
    ''', [sid])
    return curs.fetchall()

def get_recent_projects(curs, sid):
    '''Gets the 5 most recent projects from the database for user.
    Returns input id, title, course_code, and updated timestamp.'''
    curs.execute('''
        SELECT input.input_id, input.title, course.course_code,
               input.updated_at
        FROM input
        LEFT JOIN course USING (course_id)
        WHERE input.sid = %s
        ORDER BY input.updated_at DESC
        LIMIT 5
    ''', [sid])
    return curs.fetchall()