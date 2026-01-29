package com.edi.musicapp.songs;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

@Repository
public interface SongRepository extends JpaRepository<GeneratedSong, Long> {

    boolean existsByFileUrlAndAppUserEmail(String fileUrl, String email);

    List<GeneratedSong> findAllByAppUserEmail(String email);

    Optional<GeneratedSong> findByIdAndAppUserEmail(Long id, String email);
}
