-- savoir+ v2 : schema complet de la base de donnees, 20 tables (mysql).
-- fichier genere par database/generate_sql.py a partir des modeles django (ne pas modifier a la main).
-- convention : tout est ecrit en minuscules (mots-cles, tables, colonnes, index).
-- cles etrangeres : on delete restrict / cascade / set null, voir instructions.md (section base de donnees).

set names utf8mb4;
set foreign_key_checks = 0;

-- branche (ex. informatique, sciences, gestion)
create table branch (
    id bigint not null auto_increment primary key,
    name varchar(100) not null,
    description longtext not null,
    constraint uq_branch_name unique (name)
) engine = innodb default charset = utf8mb4;

-- domaine regroupant des matieres ; seuil de certification commun a tous les domaines (v2)
create table domain (
    id bigint not null auto_increment primary key,
    branch_id bigint not null,
    name varchar(150) not null,
    description longtext not null,
    certification_threshold decimal(5, 2) not null default 70,
    constraint uq_domain_branch_id_name unique (branch_id, name),
    constraint fk_domain_branch_id foreign key (branch_id) references branch (id) on delete restrict
) engine = innodb default charset = utf8mb4;
create index idx_domain_branch_id on domain (branch_id);

-- matiere appartenant a un domaine ; vignette deposee (image) ou en ligne (image_url)
create table subject (
    id bigint not null auto_increment primary key,
    domain_id bigint not null,
    name varchar(150) not null,
    description longtext not null,
    image varchar(255) not null,
    image_url varchar(500) not null,
    constraint uq_subject_domain_id_name unique (domain_id, name),
    constraint fk_subject_domain_id foreign key (domain_id) references domain (id) on delete restrict
) engine = innodb default charset = utf8mb4;
create index idx_subject_domain_id on subject (domain_id);

-- compte (role : admin ou learner) ; profil facultatif, langue, preferences de notifications, invitation
create table `user` (
    id bigint not null auto_increment primary key,
    password varchar(128) not null,
    last_login datetime(6) null,
    last_name varchar(100) not null,
    first_name varchar(100) not null,
    email varchar(255) not null,
    role varchar(20) not null default 'learner',
    is_active tinyint(1) not null default 1,
    created_at datetime(6) not null,
    study_level varchar(60) not null,
    field_of_study varchar(100) not null,
    avatar varchar(255) not null,
    language varchar(5) not null default 'fr',
    terms_accepted_at datetime(6) null,
    deactivated_at datetime(6) null,
    invited_at datetime(6) null,
    notify_new_courses tinyint(1) not null default 1,
    notify_results tinyint(1) not null default 1,
    notify_reminders tinyint(1) not null default 1,
    notify_assistant tinyint(1) not null default 0,
    constraint uq_user_email unique (email)
) engine = innodb default charset = utf8mb4;

-- cours (pdf du cours, pdf du resume, statut draft / published / archived, nombre de pages)
create table course (
    id bigint not null auto_increment primary key,
    subject_id bigint not null,
    title varchar(200) not null,
    description longtext not null,
    course_pdf varchar(255) not null,
    summary_pdf varchar(255) not null,
    status varchar(20) not null default 'draft',
    published_at datetime(6) null,
    page_count integer unsigned not null default 0,
    created_by bigint not null,
    created_at datetime(6) not null,
    updated_at datetime(6) not null,
    constraint fk_course_subject_id foreign key (subject_id) references subject (id) on delete restrict,
    constraint fk_course_created_by foreign key (created_by) references `user` (id) on delete restrict
) engine = innodb default charset = utf8mb4;
create index idx_course_subject_id on course (subject_id);
create index idx_course_created_by on course (created_by);

-- quiz d'un cours pour un niveau (easy, medium, hard) ; statut, ordre aleatoire, chronometre
create table quiz (
    id bigint not null auto_increment primary key,
    course_id bigint not null,
    difficulty varchar(10) not null,
    title varchar(200) not null,
    status varchar(20) not null default 'published',
    shuffle tinyint(1) not null default 0,
    time_limit integer unsigned null,
    created_at datetime(6) not null,
    constraint uq_quiz_course_id_difficulty unique (course_id, difficulty),
    constraint fk_quiz_course_id foreign key (course_id) references course (id) on delete cascade
) engine = innodb default charset = utf8mb4;
create index idx_quiz_course_id on quiz (course_id);

-- historique des imports excel (avec rapport json des lignes rejetees)
create table question_import (
    id bigint not null auto_increment primary key,
    course_id bigint not null,
    imported_by bigint not null,
    file_name varchar(255) not null,
    imported_at datetime(6) not null,
    rows_imported integer unsigned not null default 0,
    rows_rejected integer unsigned not null default 0,
    difficulty varchar(10) not null,
    report longtext not null,
    constraint fk_question_import_course_id foreign key (course_id) references course (id) on delete cascade,
    constraint fk_question_import_imported_by foreign key (imported_by) references `user` (id) on delete restrict
) engine = innodb default charset = utf8mb4;
create index idx_question_import_course_id on question_import (course_id);
create index idx_question_import_imported_by on question_import (imported_by);

-- question d'un quiz (choix unique)
create table question (
    id bigint not null auto_increment primary key,
    quiz_id bigint not null,
    statement longtext not null,
    explanation longtext not null,
    points decimal(5, 2) not null default 1,
    import_id bigint null,
    constraint fk_question_quiz_id foreign key (quiz_id) references quiz (id) on delete cascade,
    constraint fk_question_import_id foreign key (import_id) references question_import (id) on delete set null
) engine = innodb default charset = utf8mb4;
create index idx_question_quiz_id on question (quiz_id);
create index idx_question_import_id on question (import_id);

-- choix de reponse d'une question
create table choice (
    id bigint not null auto_increment primary key,
    question_id bigint not null,
    label varchar(500) not null,
    is_correct tinyint(1) not null default 0,
    constraint fk_choice_question_id foreign key (question_id) references question (id) on delete cascade
) engine = innodb default charset = utf8mb4;
create index idx_choice_question_id on choice (question_id);

-- passage d'un quiz (mode full ou mistakes = revision des erreurs, non comptee)
create table quiz_attempt (
    id bigint not null auto_increment primary key,
    user_id bigint not null,
    quiz_id bigint not null,
    started_at datetime(6) not null,
    submitted_at datetime(6) null,
    score decimal(6, 2) null,
    mode varchar(10) not null default 'full',
    source_attempt_id bigint null,
    question_order longtext not null,
    shuffle_seed integer unsigned not null default 0,
    deadline datetime(6) null,
    constraint fk_quiz_attempt_user_id foreign key (user_id) references `user` (id) on delete cascade,
    constraint fk_quiz_attempt_quiz_id foreign key (quiz_id) references quiz (id) on delete cascade,
    constraint fk_quiz_attempt_source_attempt_id foreign key (source_attempt_id) references quiz_attempt (id) on delete set null
) engine = innodb default charset = utf8mb4;
create index idx_quiz_attempt_user_id on quiz_attempt (user_id);
create index idx_quiz_attempt_quiz_id on quiz_attempt (quiz_id);
create index idx_quiz_attempt_source_attempt_id on quiz_attempt (source_attempt_id);

-- reponse donnee a une question (choice_id vide = sans reponse)
create table attempt_answer (
    id bigint not null auto_increment primary key,
    attempt_id bigint not null,
    question_id bigint not null,
    choice_id bigint null,
    constraint uq_attempt_answer_attempt_id_question_id unique (attempt_id, question_id),
    constraint fk_attempt_answer_attempt_id foreign key (attempt_id) references quiz_attempt (id) on delete cascade,
    constraint fk_attempt_answer_question_id foreign key (question_id) references question (id) on delete cascade,
    constraint fk_attempt_answer_choice_id foreign key (choice_id) references choice (id) on delete set null
) engine = innodb default charset = utf8mb4;
create index idx_attempt_answer_attempt_id on attempt_answer (attempt_id);
create index idx_attempt_answer_question_id on attempt_answer (question_id);
create index idx_attempt_answer_choice_id on attempt_answer (choice_id);

-- suivi d'un apprenant sur un cours (meilleur score en %, rappels de revision)
create table progress (
    id bigint not null auto_increment primary key,
    user_id bigint not null,
    course_id bigint not null,
    best_score decimal(5, 2) not null default 0,
    attempts_count integer unsigned not null default 0,
    last_attempt_at datetime(6) null,
    review_step smallint unsigned not null default 0,
    next_review_at datetime(6) null,
    constraint uq_progress_user_id_course_id unique (user_id, course_id),
    constraint fk_progress_user_id foreign key (user_id) references `user` (id) on delete cascade,
    constraint fk_progress_course_id foreign key (course_id) references course (id) on delete cascade
) engine = innodb default charset = utf8mb4;
create index idx_progress_user_id on progress (user_id);
create index idx_progress_course_id on progress (course_id);

-- certification d'un apprenant pour un domaine
create table certification (
    id bigint not null auto_increment primary key,
    user_id bigint not null,
    domain_id bigint not null,
    average_score decimal(5, 2) not null,
    issued_at datetime(6) not null,
    certificate_code varchar(30) not null,
    constraint uq_certification_certificate_code unique (certificate_code),
    constraint uq_certification_user_id_domain_id unique (user_id, domain_id),
    constraint fk_certification_user_id foreign key (user_id) references `user` (id) on delete cascade,
    constraint fk_certification_domain_id foreign key (domain_id) references domain (id) on delete restrict
) engine = innodb default charset = utf8mb4;
create index idx_certification_user_id on certification (user_id);
create index idx_certification_domain_id on certification (domain_id);

-- lecture du pdf d'un cours : pages vues (« % lu »)
create table course_reading (
    id bigint not null auto_increment primary key,
    user_id bigint not null,
    course_id bigint not null,
    pages_seen longtext not null,
    page_count integer unsigned not null default 0,
    last_page integer unsigned not null default 1,
    started_at datetime(6) not null,
    updated_at datetime(6) not null,
    completed_at datetime(6) null,
    constraint uq_course_reading_user_id_course_id unique (user_id, course_id),
    constraint fk_course_reading_user_id foreign key (user_id) references `user` (id) on delete cascade,
    constraint fk_course_reading_course_id foreign key (course_id) references course (id) on delete cascade
) engine = innodb default charset = utf8mb4;
create index idx_course_reading_user_id on course_reading (user_id);
create index idx_course_reading_course_id on course_reading (course_id);

-- note (1 a 5) et avis d'un apprenant sur un cours
create table course_review (
    id bigint not null auto_increment primary key,
    user_id bigint not null,
    course_id bigint not null,
    rating smallint unsigned not null,
    comment longtext not null,
    created_at datetime(6) not null,
    updated_at datetime(6) not null,
    constraint uq_course_review_user_id_course_id unique (user_id, course_id),
    constraint fk_course_review_user_id foreign key (user_id) references `user` (id) on delete cascade,
    constraint fk_course_review_course_id foreign key (course_id) references course (id) on delete cascade
) engine = innodb default charset = utf8mb4;
create index idx_course_review_user_id on course_review (user_id);
create index idx_course_review_course_id on course_review (course_id);

-- notifications (cloche et e-mail)
create table notification (
    id bigint not null auto_increment primary key,
    user_id bigint not null,
    kind varchar(20) not null default 'info',
    title varchar(200) not null,
    body longtext not null,
    url varchar(300) not null,
    created_at datetime(6) not null,
    read_at datetime(6) null,
    emailed tinyint(1) not null default 0,
    constraint fk_notification_user_id foreign key (user_id) references `user` (id) on delete cascade
) engine = innodb default charset = utf8mb4;
create index idx_notification_user_id on notification (user_id);
create index idx_notification_user_read on notification (user_id, read_at);

-- journal des activites (sert aussi de journal d'audit)
create table activity_log (
    id bigint not null auto_increment primary key,
    actor_id bigint null,
    kind varchar(30) not null,
    label varchar(255) not null,
    detail varchar(255) not null,
    created_at datetime(6) not null,
    constraint fk_activity_log_actor_id foreign key (actor_id) references `user` (id) on delete set null
) engine = innodb default charset = utf8mb4;
create index idx_activity_log_actor_id on activity_log (actor_id);

-- conversation avec l'assistant pedagogique
create table conversation (
    id bigint not null auto_increment primary key,
    user_id bigint not null,
    course_id bigint null,
    title varchar(200) not null,
    created_at datetime(6) not null,
    updated_at datetime(6) not null,
    constraint fk_conversation_user_id foreign key (user_id) references `user` (id) on delete cascade,
    constraint fk_conversation_course_id foreign key (course_id) references course (id) on delete set null
) engine = innodb default charset = utf8mb4;
create index idx_conversation_user_id on conversation (user_id);
create index idx_conversation_course_id on conversation (course_id);

-- message d'une conversation (sources citees, moteur, jetons)
create table message (
    id bigint not null auto_increment primary key,
    conversation_id bigint not null,
    role varchar(10) not null,
    content longtext not null,
    sources longtext not null,
    provider varchar(30) not null,
    tokens_in integer unsigned not null default 0,
    tokens_out integer unsigned not null default 0,
    flagged tinyint(1) not null default 0,
    created_at datetime(6) not null,
    constraint fk_message_conversation_id foreign key (conversation_id) references conversation (id) on delete cascade
) engine = innodb default charset = utf8mb4;
create index idx_message_conversation_id on message (conversation_id);

-- extraits de texte des pdf (index de recherche de l'assistant)
create table course_chunk (
    id bigint not null auto_increment primary key,
    course_id bigint not null,
    source varchar(10) not null default 'cours',
    page integer unsigned not null,
    text longtext not null,
    constraint fk_course_chunk_course_id foreign key (course_id) references course (id) on delete cascade
) engine = innodb default charset = utf8mb4;
create index idx_course_chunk_course_id on course_chunk (course_id);

-- donnees initiales : les trois branches de la maquette.
insert into branch (name, description) values ('Informatique', ''), ('Sciences', ''), ('Gestion', '');

set foreign_key_checks = 1;
