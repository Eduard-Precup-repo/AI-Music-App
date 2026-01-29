package com.edi.musicapp.songs;

import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.security.Principal;
import java.util.List;

@RestController
@RequestMapping("/api/v1/songs")
@RequiredArgsConstructor
public class SongController {

    private final SongService songService;

    @PostMapping("/save")
    public ResponseEntity<?> saveSong(@RequestBody GeneratedSongRequest request, Principal principal) {
        try {
            songService.saveSong(request, principal.getName());
            return ResponseEntity.ok("Song saved successfully.");
        } catch (IllegalStateException e) {
            return ResponseEntity.badRequest().body(e.getMessage());
        }
    }

    @PutMapping("/{id}/name")
    public ResponseEntity<?> updateName(
            @PathVariable Long id,
            @RequestBody UpdateSongNameRequest request,
            Principal principal) {
        try {
            songService.updateSongName(id, request, principal.getName());
            return ResponseEntity.ok("Name updated successfully");
        } catch (IllegalStateException e) {
            return ResponseEntity.badRequest().body(e.getMessage());
        }
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<?> deleteSong(@PathVariable Long id, Principal principal) {
        try {
            songService.deleteSong(id, principal.getName());
            return ResponseEntity.ok("Song deleted successfully");
        } catch (IllegalStateException e) {
            return ResponseEntity.status(HttpStatus.FORBIDDEN).body(e.getMessage());
        }
    }

    @GetMapping("/my-library")
    public ResponseEntity<List<GeneratedSong>> getMyLibrary(Principal principal) {
        return ResponseEntity.ok(songService.getUserLibrary(principal.getName()));
    }
}