def get_all_projects(curs, sid):
    '''Gets all projects from the database for user'''
    curs.execute('SELECT title, course_id FROM input where sid = %s', sid)
    projects = curs.fetchall()
    return projects

def get_all_tags(curs, sid):
    '''Gets all tags from the database for user'''
    curs.execute('SELECT name, description FROM tag where sid = %s', sid)
    tags = curs.fetchall()
    for tag in tags:
        if tag['description'] is None:
            tag['description'] = ''
    return tags