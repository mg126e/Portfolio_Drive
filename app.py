''' 
This is the main app.py file that implements our flask app.

Provides routes for user accounts, profile editing, searching and viewing
items, downloading attachments, and creating items with tags and files.
'''

from flask import (Flask, render_template, make_response, url_for, abort, request,
                   redirect, flash, session, send_from_directory, jsonify)
from werkzeug.utils import secure_filename
from flask_wtf.csrf import CSRFProtect
app = Flask(__name__)
from datetime import date # for file_upload
import pymysql
import sys, os
import secrets
import cs304dbi as dbi
print(dbi.conf('projectdrive_db'))
from datetime import date 
import login_register_helpers as lrh # handles login and register logic
import edit_profile as eph # handles edit profile
import search as sch # handles search tag and titles
import file_upload as fuh # handles create input and upload files
import file_download as fdh #handles download files
import home_file_finder as hff # handles getting all of user's tags and files for home page
import tag as tgh # handles edit and delete tags
import sharing as shr # handles input sharing between users

# we need a secret_key to use flash() and sessions
app.secret_key = secrets.token_hex()
# enables CSRF protection
app.secret_key = secrets.token_hex()
csrf = CSRFProtect(app)

# This gets us better error messages for certain common request errors
app.config['TRAP_BAD_REQUEST_ERRORS'] = True

app.config['UPLOADS'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB limit

@app.route('/')
def home():
    '''Displays the home page when user logs in, otherwise displays the login page.
    For a logged-in user, retrieves their profile information and renders
    main.html.
    '''
    if 'username' in session:
        username = session['username']
        sid = session['sid']
        with dbi.connect() as conn:
            with dbi.dict_cursor(conn) as curs:
                found, row = eph.get_student_info(curs, sid)
                tags = hff.get_all_tags(curs, sid)
                projects = hff.get_all_projects(curs, sid)
                recents = hff.get_recent_projects(curs, sid)
        if found:
            return render_template('main.html', 
                page_title='Main', 
                username=session['username'], 
                info=row, 
                tags=tags, 
                projects=projects, 
                recents=recents)
        else:
            return redirect(url_for('logout'))
    else:
        return render_template('login.html', page_title='Login')

@app.route('/about/')
def about():
    '''Display the PortfolioDrive about page.'''
    return render_template('about.html', page_title='About Page')

@app.route('/login/', methods=['POST', 'GET'])
def login():
    '''Displays the login page and handles login requests.'''
    if request.method == 'GET':
        return render_template('login.html', page_title='Login')
    else:
        email = request.form.get('email')
        password = request.form.get('password')
        if email != '' and password != '':
            with dbi.connect() as conn:
                with dbi.dict_cursor(conn) as curs: 
                    login_correct = lrh.login_helper(email, password, curs, conn)
                    if login_correct:
                        username = session['username']
                        flash('successfully logged in as '+username)
                        return redirect(url_for('home'))
                    else:
                        flash('login or password incorrect. Try again or register', 'error')
                        return redirect(url_for('login'))
        else:
            flash('enter all fields', 'error')
            return redirect(url_for('login'))

@app.route('/register/', methods=['POST', 'GET'])
def register():
    '''Displays the registration page and handles registration requests. 
    Each user must have a unique email but may have the same username as others. 
    Email must be a college/university email address.'''
    if request.method == 'GET':
        return render_template('register.html', page_title='Register')
    else:
        email = request.form.get('email')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')
        if email != '' and password1 != '' and password2 != '':
            if password1 != password2:
                flash('passwords do not match', 'error')
                return redirect(url_for('register'))
            else:
                with dbi.connect() as conn:
                    with dbi.dict_cursor(conn) as curs:
                        if lrh.register_helper(email, request.form.get('username'), password1, password2, conn, curs):
                            return redirect(url_for('home'))
                        else:
                            return redirect(url_for('register'))
        else:
            flash('enter all fields', 'error')
            return redirect(url_for('register'))

@app.route('/logout/')
def logout():
    '''Logs out the user and clears the session. Directing to home redirects to login page'''
    session.clear()
    return redirect(url_for('home'))

@app.route('/home/editProfile/', methods=['POST', 'GET'])
def editProfile():
    '''Display or save the logged-in user's profile.'''
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to search tags.')
        return redirect(url_for('home'))

    if request.method == 'GET':
        with dbi.connect() as conn:
            with dbi.dict_cursor(conn) as curs:
                profile_exist, majors, row = eph.get_profile(conn, curs, sid)
                if not profile_exist:
                    flash('Profile not found.')
                    return redirect(url_for('logout'))
                major1, major2 = majors
                print(row)
                return render_template('editProfile.html', page_title='Edit Profile', info=row, major1=major1, major2=major2)
    else:
        major1 = request.form.get('major1')
        major2 = request.form.get('major2')
        institution = request.form.get('institution')
        graduation_year = request.form.get('grad_year')
        with dbi.connect() as conn:
            with dbi.dict_cursor(conn) as curs:
                eph.update_profile(conn, curs, sid, major1, major2, institution, graduation_year)
        flash('Profile updated successfully.')
        return redirect(url_for('home'))

@app.route('/query/')
def search():
    '''Search the logged-in user's items by tag or title, and display all results.
    It allows users to search multiple tags separated by commas.'''
    #get current user
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to search tags.')
        return redirect(url_for('home'))

    query_type = request.args.get('query_type')
    query = request.args.get('query', '').strip()
    results=[]
    #check the query, if valid, get the tags
    if query and query_type:
        with dbi.connect() as conn:
            #search for tags
            if query_type == 'tag':
                results = sch.get_input_from_tag(conn, sid, query)
            #search for title
            else:
                results = sch.get_input_from_title(conn, sid, query)
            #for testing: flash(results)
            #Add al tags to each result input
            results = sch.get_tags_from_results(conn, sid, results)
    #if not valid, flash messages
    else:
        flash('Enter a valid query or type to search.')

    return render_template(
        'search.html',
        page_title='Search by Tag',
        query=query,
        query_type=query_type,
        results=results
    )

@app.route('/view_input/<input_id>')
def view_input(input_id):
    '''Display an input with the tags and file attachments(if any) owned by the logged-in user.
    Returns a 404 response if the item is not found or is not owned by the logged-in user.'''
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to view inputs.')
        return redirect(url_for('home'))
    
    with dbi.connect() as conn:
        #insepct ownership of item
        access = shr.get_item_ownerinfo(conn, input_id, sid)
        if access is None:
            flash('Error: item does not exist.')
            return redirect(url_for('home'))
        owner_sid = access['owner_sid']
        can_edit = (sid == owner_sid and access['permission'] == 'private')

        input_object = sch.get_object_from_input(conn, owner_sid, input_id)
        #don't allow for nonexisting input query
        if input_object is None:
            flash('Error: item does not exist.')
            return redirect(url_for('home'))
        tags = sch.get_tags_from_input(conn, owner_sid, input_id)
        file = sch.get_uploadedfile_from_input(conn, input_id)

        public_tag_ids = set()
        if can_edit:
            public_tag_ids={tag['tag_id'] 
                for tag in tags
                if shr.tag_is_public(conn, tag['tag_id'])
            }

    return render_template(
        'viewInput.html',
        input=input_object,
        tags=tags,
        file=file,
        can_edit=can_edit,
        public_tag_ids=public_tag_ids,
        page_title='View Item'
        )

@app.route('/delete_input/<input_id>/', methods=['POST'])
def delete_project(input_id):
    '''Deletes an input and its associated file attachment (if any) owned by the logged-in user.'''
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to delete project.')
        return redirect(url_for('home'))
    
    with dbi.connect() as conn:
        conn.begin()
        shr.lock_owner(conn, sid)
        access = shr.get_item_ownerinfo(conn, input_id, sid)
        if access is None or access['owner_sid'] != sid:
            flash('Error: item unavailable')
            return redirect(url_for('view_input', input_id=input_id))
        if access['permission'] == 'public':
            flash('Error: item marked public and cannot be deleted by you.')
            return redirect(url_for('view_input', input_id=input_id))
        
        input_object = sch.get_object_from_input(conn, sid, input_id)
        #don't allow for nonexisting input query
        if input_object is None:
            flash('Unable to find project, try again later.')
            return redirect(url_for('home'))
    
        #get the file attachment (if any) before deleting the input
        file = sch.get_uploadedfile_from_input(conn, input_id)
        #delete the project/input and its associated file attachment (if any)
        tags = fuh.delete_project(conn, sid, input_id)
        conn.commit()
        
        #deletes any tags that are no longer associated with any inputs
        tgh.delete_assocaited_tags(conn, sid, tags)
        conn.commit()
        
    #remove the stored file from disk if it exists
    if file is not None:
        fuh.remove_stored_file(app.config['UPLOADS'], file['storage_key'])
        
    flash('Project deleted successfully.')
    return redirect(url_for('home'))

@app.route('/view_input/<input_id>/edit/', methods=['GET', 'POST'])
def editInput(input_id):
    '''Display the form for editing an existing item: It's course number, title, description, and the file attachment'''
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to edit an item.')
        return redirect(url_for('home'))
    
    with dbi.connect() as conn:
        conn.begin()
        shr.lock_owner(conn, sid)

        # None if the item doesn't exist or doesn't belong to this user
        input_object = sch.get_object_from_input(conn, sid, input_id)
        if input_object is None:
            abort(404)

        #checks access info of input
        access = shr.get_item_ownerinfo(conn, input_id, sid)
        if access is None or access['permission'] == 'public':
            flash('Error: item marked public and cannot be deleted by you.')
            return redirect(url_for('view_input', input_id=input_id))
            
        old_file = sch.get_uploadedfile_from_input(conn, input_id)

        # shows the form filled in with its current values
        if request.method == 'GET':
            current_tags = sch.get_tags_from_input(conn, sid, input_id)
            tags_text = ', '.join(t['name'] for t in current_tags)
            return render_template('editInput.html',
                                   input=input_object,
                                   file=old_file,
                                   tags_text=tags_text,
                                   page_title='Edit Item')
        # read the form
        course_number = request.form['course_number'].strip()
        name = request.form['name'].strip()
        text_content = request.form.get('text_content', '')
        # the tags field has every tag the item should have after saving
        tags = fuh.parse_tags(request.form.get('tags',''))
        if any(len(t) > 50 for t in tags):
            flash ('Each tag must be 50 characters or less.', 'error')
            return redirect(url_for('editInput', input_id=input_id))
        f = request.files.get('file')
        has_new_file = f is not None and f.filename != ''
        remove_file = request.form.get('remove_file') == 'on'

        if not name or not course_number:
            flash ('Title can not be empty and course number cannot be empty.', 'error')
            return redirect(url_for('editInput', input_id=input_id))

        # same as the upload form. an item needs text or a file
        has_file = has_new_file or (old_file is not None and not remove_file)
        if not text_content and not has_file:
            flash('An item needs a file or some text.', 'error')
            return redirect(url_for('editInput', input_id=input_id))

        new_stored_name = None
        try:
            # find the course or create it (same helper the upload form uses)
            course_id = fuh.get_or_create_course(conn, sid, course_number)
            fuh.update_item(conn, sid, input_id, course_id, name, text_content)
            fuh.update_item_tags(conn, sid, input_id, tags)
            if has_new_file:
                #new upload replaces the old attachment or adds the first one
                original_name, new_stored_name = fuh.save_file(f, app.config['UPLOADS'])
                fuh.delete_file_attachment(conn, input_id)
                fuh.add_file_attachment(conn, input_id, original_name, new_stored_name, f.mimetype, app.config['UPLOADS'])
            elif remove_file and old_file is not None:
                fuh.delete_file_attachment(conn, input_id)
            conn.commit() #the item, course, and attachment change together
        except Exception:
            conn.rollback()
            if new_stored_name:
                fuh.remove_stored_file(app.config['UPLOADS'], new_stored_name)
            raise
    
    if old_file is not None and (has_new_file or remove_file):
        fuh.remove_stored_file(app.config['UPLOADS'], old_file['storage_key'])
    flash('Item updated successfully.')
    return redirect(url_for('view_input', input_id=input_id))

@app.route('/view_input/<input_id>/share/', methods=['POST'])
def share_input(input_id):
    '''Sharing an existing input by changing edit permissions and share to other users of different emails
    Only the owner of this item can share it.'''
    sid = session.get('sid')
    if sid is None:
        return redirect(url_for('home'))

    with dbi.connect() as conn:
        conn.begin()
        shr.lock_owner(conn, sid)

        shr.update_perm(conn, sid, input_id)
        conn.commit()
        flash('Item is now public and read-only.')
    return redirect(url_for('view_input', input_id=input_id))
            
@app.route('/download_file/<int:file_id>')
def download_file(file_id):
    '''Send an attachment owned by the logged-in user
    Returns a 404 response if the file is not found or the user cannot access it.'''
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to view this file.')
        return redirect(url_for('home'))

    with dbi.connect() as conn:
        file = fdh.get_file_info(conn, sid, file_id)
        #don't allow for nonexisting file query
        if file is None:
            abort(404)

    return send_from_directory(
        app.config['UPLOADS'],
        file['storage_key'],
        mimetype=file['content_type'],
        download_name=file['original_filename']
    )

@app.route('/tags/<int:tag_id>/edit/', methods=['GET', 'POST'])
def edit_tag(tag_id):
    '''Display and handle the form for renaming a tag or changing its description.
    the change applies to every item that has the tag.'''
    #get current user
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to see, edit, or delete tags.')
        return redirect(url_for('home'))
        
    with dbi.connect() as conn:
        conn.begin()
        shr.lock_owner(conn, sid)

        #get tag. none if the tag doesn't exist or belongs to another user
        tag=tgh.get_user_tag(conn, sid, tag_id)
        if tag is None:
            flash('Tag not exist')
            return redirect(url_for('manage_tags'))
        if shr.tag_is_public(conn, tag_id):
            flash('Tag is related to a public item, cannot be edited')
            return redirect(url_for('manage_tags'))

        #GET display edit form
        if request.method == 'GET':
            return render_template('editTag.html',tag=tag,page_title='Edit Tag')

        #POST
        #get user input
        new_name = request.form.get('name').strip().lower()
        new_description = request.form.get('description', '').strip()
        #check new name
        if not new_name:
            flash('Please enter a valid new username or click cancel', 'error')
            return redirect(url_for('edit_tag', tag_id=tag_id))
        if ',' in new_name:
            flash('A tag cannot contain a comma.', 'error')
            return redirect(url_for('edit_tag', tag_id=tag_id))
        if len(new_name)>50:
            flash('A tag name must be 50 hcaracters or fewer.', 'error')
            return redirect(url_for('edit_tag', tag_id=tag_id))
        
        #update tag, error if the user already has a tag with that name
        try:
            tgh.update_tag(conn, sid, tag_id, new_name, new_description)
        except pymysql.IntegrityError: #if tag of the same name already exists
            conn.rollback()
            flash('You already have a tag with that name. Please choose a different name!')
            return redirect(url_for('edit_tag', tag_id=tag_id))
        flash('Tag updated successfully for all items.')
        return redirect(url_for('manage_tags'))

@app.route('/tags/')
def manage_tags():
    '''Lists all of the user's tags with how many items use each one. With this info,
    a tag can be deleted from every item it is on'''
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to manage tags.')
        return redirect(url_for('home'))

    with dbi.connect() as conn:
        tags = tgh.get_tags_with_counts(conn, sid)
    return render_template('manageTags.html', tags=tags, page_title='Manage Tags')

@app.route('/tags/<int:tag_id>/delete/', methods=['POST'])
def delete_tag(tag_id):
    '''Deletes a tag and removes its links from every item'''
    #get current user
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to see, edit, or delete tags.')
        return redirect(url_for('home'))
        
    with dbi.connect() as conn:
        conn.begin()
        shr.lock_owner(conn, sid)

        #get tag. None if the tag doesn't exist or belongs to another user
        tag=tgh.get_user_tag(conn, sid, tag_id)
        if not tag:
            flash('Tag not exist')
            return redirect(url_for('manage_tags'))
        if shr.tag_is_public(conn, tag_id):
            flash('Tag is related to a public item, cannot be deleted')
            return redirect(url_for('manage_tags'))

        tgh.delete_tag_link(conn, tag_id)
        tgh.delete_tag_object(conn, sid, tag_id)
        conn.commit() #commit both changes together
    flash('Tag deleted successfully for all items.')
    return redirect(url_for('manage_tags'))

@app.route('/upload/', methods=['POST', 'GET'])
def file_upload():
    '''Display the creation form and handle item submissions.'''
    # the item needs an owner, so the user must be logged in
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to create an item')
        return redirect(url_for('home'))

    if request.method == 'GET':
        return render_template('inputform.html', page_title='Create an Item')

    # the keys match the name attributes in inputform.html
    course_number = request.form['course_number']
    semester = request.form['semester']
    year = request.form['year']
    name = request.form['name']
    # Get text content, default to empty string if not provided
    text_content = request.form.get('text_content', '')

    term = f'{semester} {year}'
    # Get tags, default to empty string if not provided, split by commas, strip whitespace, convert to lowercase
    # We are keeping the tags as a set because sets hold each value at most once, making duplicates impossible.
    tag_set = {t.strip().lower()
        for t in request.form.get('tags', '').split(',') if t.strip()}
    # semester and year automatically become a tag, like "fall 2026"
    if semester != 'None':
        tag_set.add(term.lower())
    else:
        tag_set.add(str(year)) # if no semester is given, just tag the year
    # Convert the set of tags into a sorted list, to save the tags in alphabetical order
    tags = sorted(tag_set)
    
    f = request.files.get('file') 
    has_file = f is not None and f.filename != ''
    if not has_file and not text_content:
        flash('Upload a file or paste some text.', 'error')
        return redirect(url_for('file_upload'))

    stored_name = None
    with dbi.connect() as conn:
        try:
            if has_file:
                original_name, stored_name = fuh.save_file(f, app.config['UPLOADS'])

            # find the course or create a new one
            course_id = fuh.get_or_create_course(conn, sid, course_number)

            # record the term
            fuh.add_course_membership(conn, sid, course_id, term)

            #item goes into the input table
            input_id = fuh.create_item(conn, sid, course_id, name, text_content)

            # uploaded file gets its own row in file_attachment
            if has_file:
                fuh.add_file_attachment(
                    conn, input_id, original_name, stored_name, f.mimetype, app.config['UPLOADS'])

            # link the tags to the item
            fuh.add_tags(conn, sid, input_id, tags)
            conn.commit()
        except Exception as err:
            conn.rollback()
            if stored_name is not None:
                fuh.remove_stored_file(app.config['UPLOADS'], stored_name)

            if isinstance(err, pymysql.IntegrityError):
                flash('Unable to save the item, please submit again.')
                return redirect(url_for('file_upload'))
            raise
    
    flash('Successfully created item')
    return redirect(url_for('file_upload'))# point this at the item's page once it exists

@app.route('/view_input/<input_id>/unshare/', methods=['POST'])
def unshare_input(input_id):
    sid = session.get('sid')
    if sid is None:
        return redirect(url_for('home'))

    with dbi.connect() as conn:
        conn.begin()
        shr.lock_owner(conn, sid)

        access = shr.get_item_ownerinfo(conn, input_id, sid)

        if access is None or access['owner_sid'] != sid:
            abort(403)

        with dbi.dict_cursor(conn) as curs:
            curs.execute('''
                update input
                set permission = 'private'
                where input_id = %s and sid = %s
            ''', [input_id, sid])

        conn.commit()

    flash('Item is now private.')
    return redirect(url_for('view_input', input_id=input_id))

@app.route('/shared/')
def shared_items():
    '''Handles and displays shared items for a user, both shared by and for current user.'''
    sid = session.get('sid')
    if sid is None:
        flash('Please log in to view shared items.')
        return redirect(url_for('home'))
    #get all the shareed items
    with dbi.connect() as conn:
        shared_items = shr.find_shared(conn)
    return render_template(
        'share.html',
        items=shared_items,
        page_title='Shared Items'
    )

if __name__ == '__main__':
    import sys, os
    if len(sys.argv) > 1:
        port = int(sys.argv[1])
        assert(port>1024)
    else:
        port = os.getuid()
    app.debug = True
    app.run('0.0.0.0',port)