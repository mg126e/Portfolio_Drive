-- This sql alters table to implement: clearing edit permissions for shared items

-- add a editable column and sets to truw by default, meaning user can edit their own items
alter table input
add column editable boolean not null default true;

-- for items that have already been shared, clear the perm bit for editing
update input
set editable = false
where input_id in (
    select input_id from auth_users
);