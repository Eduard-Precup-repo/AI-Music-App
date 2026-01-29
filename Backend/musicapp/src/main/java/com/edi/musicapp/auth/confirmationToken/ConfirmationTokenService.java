package com.edi.musicapp.auth.confirmationToken;

import com.edi.musicapp.user.AppUser;
import lombok.AllArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.util.Optional;

@Service
@AllArgsConstructor
public class ConfirmationTokenService {
    private final ConfirmationTokenRepository confirmationTokenRepository;

    public void saveConfirmationToken(ConfirmationToken token) {
        confirmationTokenRepository.save(token);
    }

    public Optional<ConfirmationToken> getToken(String token) {
        return confirmationTokenRepository.findByToken(token);
    }

    public Optional<ConfirmationToken> getLastToken(AppUser user) {
        return confirmationTokenRepository.findFirstByAppUserOrderByCreatedAtDesc(user);
    }

    public void setConfirmedAt(String token) {
        int rowsAffected = confirmationTokenRepository.updateConfirmedAt(token, LocalDateTime.now());
        if (rowsAffected == 0) {
            throw new IllegalStateException("Token could not be confirmed. It might be invalid or already used.");
        }
    }
}
