-- savoir+ v2 : mise a jour v1 -> v2 (sqlite).
-- fichier genere par database/generate_sql.py a partir des modeles django (ne pas modifier a la main).
-- convention : tout est ecrit en minuscules (mots-cles, tables, colonnes, index).
-- cles etrangeres : on delete restrict / cascade / set null, voir instructions.md (section base de donnees).

-- a executer sur une base v1 creee par script sql, puis : python manage.py migrate --fake
-- (avec une base geree par django, utiliser simplement : python manage.py migrate)

pragma foreign_keys = on;

-- user : nouvelles colonnes v2
alter table "user" add column study_level varchar(60) not null default '';
alter table "user" add column field_of_study varchar(100) not null default '';
alter table "user" add column avatar varchar(255) not null default '';
alter table "user" add column language varchar(5) not null default 'fr';
alter table "user" add column terms_accepted_at datetime null;
alter table "user" add column deactivated_at datetime null;
alter table "user" add column invited_at datetime null;
alter table "user" add column notify_new_courses bool not null default true;
alter table "user" add column notify_results bool not null default true;
alter table "user" add column notify_reminders bool not null default true;
alter table "user" add column notify_assistant bool not null default false;

-- subject : nouvelles colonnes v2
alter table subject add column image varchar(255) not null default '';
alter table subject add column image_url varchar(500) not null default '';

-- course : nouvelles colonnes v2
alter table course add column page_count integer unsigned not null default 0;

-- quiz : nouvelles colonnes v2
alter table quiz add column status varchar(20) not null default 'published';
alter table quiz add column shuffle bool not null default false;
alter table quiz add column time_limit integer unsigned null;

-- question_import : nouvelles colonnes v2
alter table question_import add column difficulty varchar(10) not null default '';
alter table question_import add column report text not null default '';

-- quiz_attempt : nouvelles colonnes v2
alter table quiz_attempt add column mode varchar(10) not null default 'full';
alter table quiz_attempt add column source_attempt_id integer null;
create index idx_quiz_attempt_source_attempt_id on quiz_attempt (source_attempt_id);
alter table quiz_attempt add column question_order text not null default '';
alter table quiz_attempt add column shuffle_seed integer unsigned not null default 0;
alter table quiz_attempt add column deadline datetime null;

-- progress : nouvelles colonnes v2
alter table progress add column review_step smallint unsigned not null default 0;
alter table progress add column next_review_at datetime null;

-- les cours existants restent publies ou brouillons ; les quiz existants restent visibles
update quiz set status = 'published';

-- lecture du pdf d'un cours : pages vues (« % lu »)
create table course_reading (
    id integer not null primary key autoincrement,
    user_id integer not null,
    course_id integer not null,
    pages_seen text not null,
    page_count integer unsigned not null default 0,
    last_page integer unsigned not null default 1,
    started_at datetime not null,
    updated_at datetime not null,
    completed_at datetime null,
    constraint uq_course_reading_user_id_course_id unique (user_id, course_id),
    constraint fk_course_reading_user_id foreign key (user_id) references "user" (id) on delete cascade deferrable initially deferred,
    constraint fk_course_reading_course_id foreign key (course_id) references course (id) on delete cascade deferrable initially deferred
);
create index idx_course_reading_user_id on course_reading (user_id);
create index idx_course_reading_course_id on course_reading (course_id);

-- note (1 a 5) et avis d'un apprenant sur un cours
create table course_review (
    id integer not null primary key autoincrement,
    user_id integer not null,
    course_id integer not null,
    rating smallint unsigned not null,
    comment text not null,
    created_at datetime not null,
    updated_at datetime not null,
    constraint uq_course_review_user_id_course_id unique (user_id, course_id),
    constraint fk_course_review_user_id foreign key (user_id) references "user" (id) on delete cascade deferrable initially deferred,
    constraint fk_course_review_course_id foreign key (course_id) references course (id) on delete cascade deferrable initially deferred
);
create index idx_course_review_user_id on course_review (user_id);
create index idx_course_review_course_id on course_review (course_id);

-- notifications (cloche et e-mail)
create table notification (
    id integer not null primary key autoincrement,
    user_id integer not null,
    kind varchar(20) not null default 'info',
    title varchar(200) not null,
    body text not null,
    url varchar(300) not null,
    created_at datetime not null,
    read_at datetime null,
    emailed bool not null default false,
    constraint fk_notification_user_id foreign key (user_id) references "user" (id) on delete cascade deferrable initially deferred
);
create index idx_notification_user_id on notification (user_id);
create index idx_notification_user_read on notification (user_id, read_at);

-- journal des activites (sert aussi de journal d'audit)
create table activity_log (
    id integer not null primary key autoincrement,
    actor_id integer null,
    kind varchar(30) not null,
    label varchar(255) not null,
    detail varchar(255) not null,
    created_at datetime not null,
    constraint fk_activity_log_actor_id foreign key (actor_id) references "user" (id) on delete set null deferrable initially deferred
);
create index idx_activity_log_actor_id on activity_log (actor_id);

-- conversation avec l'assistant pedagogique
create table conversation (
    id integer not null primary key autoincrement,
    user_id integer not null,
    course_id integer null,
    title varchar(200) not null,
    created_at datetime not null,
    updated_at datetime not null,
    constraint fk_conversation_user_id foreign key (user_id) references "user" (id) on delete cascade deferrable initially deferred,
    constraint fk_conversation_course_id foreign key (course_id) references course (id) on delete set null deferrable initially deferred
);
create index idx_conversation_user_id on conversation (user_id);
create index idx_conversation_course_id on conversation (course_id);

-- message d'une conversation (sources citees, moteur, jetons)
create table message (
    id integer not null primary key autoincrement,
    conversation_id integer not null,
    role varchar(10) not null,
    content text not null,
    sources text not null,
    provider varchar(30) not null,
    tokens_in integer unsigned not null default 0,
    tokens_out integer unsigned not null default 0,
    flagged bool not null default false,
    created_at datetime not null,
    constraint fk_message_conversation_id foreign key (conversation_id) references conversation (id) on delete cascade deferrable initially deferred
);
create index idx_message_conversation_id on message (conversation_id);

-- extraits de texte des pdf (index de recherche de l'assistant)
create table course_chunk (
    id integer not null primary key autoincrement,
    course_id integer not null,
    source varchar(10) not null default 'cours',
    page integer unsigned not null,
    text text not null,
    constraint fk_course_chunk_course_id foreign key (course_id) references course (id) on delete cascade deferrable initially deferred
);
create index idx_course_chunk_course_id on course_chunk (course_id);
