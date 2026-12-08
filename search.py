'''Helpers for searching page.'''

import cs304dbi as dbi

def get_input_from_tag(conn, sid, tag):
    '''Get the user's inputs that have *at least one of the searched tags*.
    Order by the number of matching tags, then updated time.
    Returns a list of dictionaries with input title, id, course code,
    and updated_at.'''
    # split tags into a list
    tags = []
    for tg in tag.split(','):
        tg = tg.strip().lower()
        if tg and tg not in tags:
            tags.append(tg)
    # return if nothing
    if not tags:
        return

    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input.title, input.input_id, course.course_code, input.updated_at,
                count(distinct tag.name) as num
            from input_to_tag
                inner join input USING (input_id)
                inner join tag USING (tag_id)
                left join course USING (course_id)
            where input.sid = %s and tag.sid = %s and tag.name in %s
            group by input.input_id, input.title,
                course.course_code, input.updated_at
            order by num desc, input.updated_at desc''',
            [sid, sid, tuple(tags)])
        return curs.fetchall()

def get_input_from_title(conn, sid, title):
    '''Get the user's input whose titles contain the search text.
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

def get_tags_from_results(conn, sid, results):
    '''Get all associated tags to each search result for all results.
    Return a list of dictionaries matching each input with its tags'''
    if not results:
        return []
    # order input_id's for results into a list
    input_ids=[]
    for result in results:
        input_ids.append(result['input_id'])

    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select input_to_tag.input_id, tag.name
            from input_to_tag
                inner join tag using (tag_id)
            where tag.sid = %s and input_to_tag.input_id in %s
            order by tag.name''', 
            [sid, tuple(input_ids)])
        tags= curs.fetchall()
    
    # intermediate dict to map each input_id with its tags
    tag_dict = {input_id: [] for input_id in input_ids}
    for tag in tags:
        tag_dict[tag['input_id']].append(tag['name'])
    # map each input objects with its tags
    for result in results:
        result['tags'] = tag_dict[result['input_id']]
    return results

def get_uploadedfile_from_input(conn, input_id):
    '''Get the attachment record for an input.
    (no need for student id because previous query checked for sid with input_id).
    Returns a dictionary containing file id, original filename, and file size.'''
    with dbi.dict_cursor(conn) as curs:
        curs.execute('''
            select file_id, original_filename, file_size, storage_key
            from file_attachment
            where input_id = %s''',
            [input_id])
        return curs.fetchone()
