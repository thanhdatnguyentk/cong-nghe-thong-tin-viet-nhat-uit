CREATE TABLE settings (
    key VARCHAR(255) NOT NULL,
    value TEXT NOT NULL,
    PRIMARY KEY (key)
);

CREATE TABLE playlist_song (
    id INT NOT NULL AUTO_INCREMENT,
    playlist_id INT NOT NULL,
    song_id VARCHAR(32) NOT NULL, -- Assuming UUID format
    PRIMARY KEY (id)
);

CREATE TABLE artists (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    image VARCHAR(255) NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY artists_name_unique (name)
);

CREATE TABLE interactions (
    id BIGINT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    song_id VARCHAR(32) NOT NULL, -- Assuming UUID format
    liked BOOLEAN NOT NULL,
    play_count INT NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    PRIMARY KEY (id),
    INDEX interactions_created_at_index (created_at),
    INDEX interactions_updated_at_index (updated_at)
);

CREATE TABLE users (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    password VARCHAR(255) NOT NULL,
    is_admin BOOLEAN NOT NULL,
    preferences TEXT NULL,
    remember_token VARCHAR(255) NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY users_email_unique (email)
);

CREATE TABLE playlists (
    id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    rules TEXT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    PRIMARY KEY (id),
    INDEX playlists_created_at_index (created_at)
);

CREATE TABLE songs (
    id VARCHAR(32) NOT NULL COMMENT 'UUID column',
    album_id INT NOT NULL,
    artist_id INT NULL,
    title VARCHAR(255) NOT NULL,
    length DECIMAL(10, 2) NOT NULL, -- Using DECIMAL for precise length
    track INT NULL,
    disc INT NOT NULL,
    lyrics TEXT NOT NULL,
    path TEXT NOT NULL,
    mtime DATETIME NOT NULL, -- Using DATETIME for timestamp
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    PRIMARY KEY (id)
);

CREATE TABLE password_resets (
    email VARCHAR(255) NOT NULL,
    token VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL,
    INDEX password_resets_email_index (email),
    INDEX password_resets_token_index (token)
);

CREATE TABLE albums (
    id INT NOT NULL AUTO_INCREMENT,
    artist_id INT NOT NULL,
    name VARCHAR(255) NOT NULL,
    cover VARCHAR(255) NOT NULL,
    created_at DATETIME NOT NULL,
    updated_at DATETIME NOT NULL,
    PRIMARY KEY (id)
);

ALTER TABLE
    interactions ADD CONSTRAINT interactions_user_id_foreign FOREIGN KEY (user_id) REFERENCES users(id);

ALTER TABLE
    playlist_song ADD CONSTRAINT playlist_song_song_id_foreign FOREIGN KEY (song_id) REFERENCES songs(id);

ALTER TABLE
    songs ADD CONSTRAINT songs_artist_id_foreign FOREIGN KEY (artist_id) REFERENCES artists(id);

ALTER TABLE
    playlist_song ADD CONSTRAINT playlist_song_playlist_id_foreign FOREIGN KEY (playlist_id) REFERENCES playlists(id);

ALTER TABLE
    albums ADD CONSTRAINT albums_artist_id_foreign FOREIGN KEY (artist_id) REFERENCES artists(id);

ALTER TABLE
    songs ADD CONSTRAINT songs_album_id_foreign FOREIGN KEY (album_id) REFERENCES albums(id);

ALTER TABLE
    playlists ADD CONSTRAINT playlists_user_id_foreign FOREIGN KEY (user_id) REFERENCES users(id);

ALTER TABLE
    interactions ADD CONSTRAINT interactions_song_id_foreign FOREIGN KEY (song_id) REFERENCES songs(id);