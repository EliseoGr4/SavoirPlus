-- savoir+ v2 : schema complet de la base de donnees, 20 tables (sqlite).
-- fichier genere par database/generate_sql.py a partir des modeles django (ne pas modifier a la main).
-- convention : tout est ecrit en minuscules (mots-cles, tables, colonnes, index).
-- cles etrangeres : on delete restrict / cascade / set null, voir instructions.md (section base de donnees).

pragma foreign_keys = on;

-- branche (ex. informatique, sciences, gestion)
create table branch (
    id integer not null primary key autoincrement,
    name varchar(100) not null,
    description text not null,
    constraint uq_branch_name unique (name)
);

-- domaine regroupant des matieres ; seuil de certification commun a tous les domaines (v2)
create table domain (
    id integer not null primary key autoincrement,
    branch_id integer not null,
    name varchar(150) not null,
    description text not null,
    certification_threshold decimal(5, 2) not null default 70,
    constraint uq_domain_branch_id_name unique (branch_id, name),
    constraint fk_domain_branch_id foreign key (branch_id) references branch (id) on delete restrict deferrable initially deferred
);
create index idx_domain_branch_id on domain (branch_id);

-- matiere appartenant a un domaine ; vignette deposee (image) ou en ligne (image_url)
create table subject (
    id integer not null primary key autoincrement,
    domain_id integer not null,
    name varchar(150) not null,
    description text not null,
    image varchar(255) not null,
    image_url varchar(500) not null,
    constraint uq_subject_domain_id_name unique (domain_id, name),
    constraint fk_subject_domain_id foreign key (domain_id) references domain (id) on delete restrict deferrable initially deferred
);
create index idx_subject_domain_id on subject (domain_id);

-- compte (role : admin ou learner) ; profil facultatif, langue, preferences de notifications, invitation
create table "user" (
    id integer not null primary key autoincrement,
    password varchar(128) not null,
    last_login datetime null,
    last_name varchar(100) not null,
    first_name varchar(100) not null,
    email varchar(255) not null,
    role varchar(20) not null default 'learner',
    is_active bool not null default true,
    created_at datetime not null,
    study_level varchar(60) not null,
    field_of_study varchar(100) not null,
    avatar varchar(255) not null,
    language varchar(5) not null default 'fr',
    terms_accepted_at datetime null,
    deactivated_at datetime null,
    invited_at datetime null,
    notify_new_courses bool not null default true,
    notify_results bool not null default true,
    notify_reminders bool not null default true,
    notify_assistant bool not null default false,
    constraint uq_user_email unique (email)
);

-- cours (pdf du cours, pdf du resume, statut draft / published / archived, nombre de pages)
create table course (
    id integer not null primary key autoincrement,
    subject_id integer not null,
    title varchar(200) not null,
    description text not null,
    course_pdf varchar(255) not null,
    summary_pdf varchar(255) not null,
    status varchar(20) not null default 'draft',
    published_at datetime null,
    page_count integer unsigned not null default 0,
    created_by integer not null,
    created_at datetime not null,
    updated_at datetime not null,
    constraint fk_course_subject_id foreign key (subject_id) references subject (id) on delete restrict deferrable initially deferred,
    constraint fk_course_created_by foreign key (created_by) references "user" (id) on delete restrict deferrable initially deferred
);
create index idx_course_subject_id on course (subject_id);
create index idx_course_created_by on course (created_by);

-- quiz d'un cours pour un niveau (easy, medium, hard) ; statut, ordre aleatoire, chronometre
create table quiz (
    id integer not null primary key autoincrement,
    course_id integer not null,
    difficulty varchar(10) not null,
    title varchar(200) not null,
    status varchar(20) not null default 'published',
    shuffle bool not null default false,
    time_limit integer unsigned null,
    created_at datetime not null,
    constraint uq_quiz_course_id_difficulty unique (course_id, difficulty),
    constraint fk_quiz_course_id foreign key (course_id) references course (id) on delete cascade deferrable initially deferred
);
create index idx_quiz_course_id on quiz (course_id);

-- historique des imports excel (avec rapport json des lignes rejetees)
create table question_import (
    id integer not null primary key autoincrement,
    course_id integer not null,
    imported_by integer not null,
    file_name varchar(255) not null,
    imported_at datetime not null,
    rows_imported integer unsigned not null default 0,
    rows_rejected integer unsigned not null default 0,
    difficulty varchar(10) not null,
    report text not null,
    constraint fk_question_import_course_id foreign key (course_id) references course (id) on delete cascade deferrable initially deferred,
    constraint fk_question_import_imported_by foreign key (imported_by) references "user" (id) on delete restrict deferrable initially deferred
);
create index idx_question_import_course_id on question_import (course_id);
create index idx_question_import_imported_by on question_import (imported_by);

-- question d'un quiz (choix unique)
create table question (
    id integer not null primary key autoincrement,
    quiz_id integer not null,
    statement text not null,
    explanation text not null,
    points decimal(5, 2) not null default 1,
    import_id integer null,
    constraint fk_question_quiz_id foreign key (quiz_id) references quiz (id) on delete cascade deferrable initially deferred,
    constraint fk_question_import_id foreign key (import_id) references question_import (id) on delete set null deferrable initially deferred
);
create index idx_question_quiz_id on question (quiz_id);
create index idx_question_import_id on question (import_id);

-- choix de reponse d'une question
create table choice (
    id integer not null primary key autoincrement,
    question_id integer not null,
    label varchar(500) not null,
    is_correct bool not null default false,
    constraint fk_choice_question_id foreign key (question_id) references question (id) on delete cascade deferrable initially deferred
);
create index idx_choice_question_id on choice (question_id);

-- passage d'un quiz (mode full ou mistakes = revision des erreurs, non comptee)
create table quiz_attempt (
    id integer not null primary key autoincrement,
    user_id integer not null,
    quiz_id integer not null,
    started_at datetime not null,
    submitted_at datetime null,
    score decimal(6, 2) null,
    mode varchar(10) not null default 'full',
    source_attempt_id integer null,
    question_order text not null,
    shuffle_seed integer unsigned not null default 0,
    deadline datetime null,
    constraint fk_quiz_attempt_user_id foreign key (user_id) references "user" (id) on delete cascade deferrable initially deferred,
    constraint fk_quiz_attempt_quiz_id foreign key (quiz_id) references quiz (id) on delete cascade deferrable initially deferred,
    constraint fk_quiz_attempt_source_attempt_id foreign key (source_attempt_id) references quiz_attempt (id) on delete set null deferrable initially deferred
);
create index idx_quiz_attempt_user_id on quiz_attempt (user_id);
create index idx_quiz_attempt_quiz_id on quiz_attempt (quiz_id);
create index idx_quiz_attempt_source_attempt_id on quiz_attempt (source_attempt_id);

-- reponse donnee a une question (choice_id vide = sans reponse)
create table attempt_answer (
    id integer not null primary key autoincrement,
    attempt_id integer not null,
    question_id integer not null,
    choice_id integer null,
    constraint uq_attempt_answer_attempt_id_question_id unique (attempt_id, question_id),
    constraint fk_attempt_answer_attempt_id foreign key (attempt_id) references quiz_attempt (id) on delete cascade deferrable initially deferred,
    constraint fk_attempt_answer_question_id foreign key (question_id) references question (id) on delete cascade deferrable initially deferred,
    constraint fk_attempt_answer_choice_id foreign key (choice_id) references choice (id) on delete set null deferrable initially deferred
);
create index idx_attempt_answer_attempt_id on attempt_answer (attempt_id);
create index idx_attempt_answer_question_id on attempt_answer (question_id);
create index idx_attempt_answer_choice_id on attempt_answer (choice_id);

-- suivi d'un apprenant sur un cours (meilleur score en %, rappels de revision)
create table progress (
    id integer not null primary key autoincrement,
    user_id integer not null,
    course_id integer not null,
    best_score decimal(5, 2) not null default 0,
    attempts_count integer unsigned not null default 0,
    last_attempt_at datetime null,
    review_step smallint unsigned not null default 0,
    next_review_at datetime null,
    constraint uq_progress_user_id_course_id unique (user_id, course_id),
    constraint fk_progress_user_id foreign key (user_id) references "user" (id) on delete cascade deferrable initially deferred,
    constraint fk_progress_course_id foreign key (course_id) references course (id) on delete cascade deferrable initially deferred
);
create index idx_progress_user_id on progress (user_id);
create index idx_progress_course_id on progress (course_id);

-- certification d'un apprenant pour un domaine
create table certification (
    id integer not null primary key autoincrement,
    user_id integer not null,
    domain_id integer not null,
    average_score decimal(5, 2) not null,
    issued_at datetime not null,
    certificate_code varchar(30) not null,
    constraint uq_certification_certificate_code unique (certificate_code),
    constraint uq_certification_user_id_domain_id unique (user_id, domain_id),
    constraint fk_certification_user_id foreign key (user_id) references "user" (id) on delete cascade deferrable initially deferred,
    constraint fk_certification_domain_id foreign key (domain_id) references domain (id) on delete restrict deferrable initially deferred
);
create index idx_certification_user_id on certification (user_id);
create index idx_certification_domain_id on certification (domain_id);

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

-- donnees initiales : les trois branches de la maquette.
insert into branch (name, description) values ('Informatique', ''), ('Sciences', ''), ('Gestion', '');
