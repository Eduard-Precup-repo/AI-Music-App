package com.edi.musicapp.songs;

import com.edi.musicapp.user.AppUser;
import com.edi.musicapp.user.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.List;

@Service
@RequiredArgsConstructor
@Transactional
public class SongService {

    private final SongRepository songRepository;
    private final UserRepository userRepository;

    public void saveSong(GeneratedSongRequest request, String userEmail) {
        // Business Rule: Check for duplicates
        if (songRepository.existsByFileUrlAndAppUserEmail(request.getFileUrl(), userEmail)) {
            throw new IllegalStateException("Song already saved in library.");
        }

        AppUser user = userRepository.findByEmail(userEmail)
                .orElseThrow(() -> new UsernameNotFoundException("User not found"));

        GeneratedSong song = GeneratedSong.builder()
                .name(request.getName())
                .fileUrl(request.getFileUrl())
                .appUser(user)
                .build();

        songRepository.save(song);
    }

    public void updateSongName(Long songId, UpdateSongNameRequest request, String userEmail) {
        GeneratedSong song = songRepository.findByIdAndAppUserEmail(songId, userEmail)
                .orElseThrow(() -> new IllegalStateException("Song not found or unauthorized"));
        song.setName(request.getNewName());
    }

    public void deleteSong(Long songId, String userEmail) {
        GeneratedSong song = songRepository.findByIdAndAppUserEmail(songId, userEmail)
                .orElseThrow(() -> new IllegalStateException("Song not found."));
        songRepository.delete(song);
    }

    @Transactional(readOnly = true)
    public List<GeneratedSong> getUserLibrary(String userEmail) {
        return songRepository.findAllByAppUserEmail(userEmail);
    }
}
