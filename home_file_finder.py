def get_all_projects(curs, sid):
    '''Gets all projects from the database for user'''
    curs.execute('SELECT title, course_id FROM input where sid = %s', sid)
    projects = curs.fetchall()
    print(projects)
    for project in projects:
        curs.execute('SELECT course_code from course where course_id = %s', project['course_id'])
        project['course_code'] = curs.fetchone()['course_code']
    return projects

def get_all_tags(curs, sid):
    '''Gets all tags from the database for user'''
    curs.execute('SELECT name, description FROM tag where sid = %s', sid)
    tags = curs.fetchall()
    for tag in tags:
        if tag['description'] is None:
            tag.pop('description')
    return tags

def get_recent_projects(curs, sid):
    '''Gets the 5 most recent projects from the database for user'''
    curs.execute('SELECT title, course_id FROM input where sid = %s ORDER BY updated_at DESC LIMIT 5', sid)
    recents = curs.fetchall()
    for recent in recents:
        curs.execute('SELECT course_code from course where course_id = %s', recent['course_id'])
        recent['course_code'] = curs.fetchone()['course_code']
    return recents