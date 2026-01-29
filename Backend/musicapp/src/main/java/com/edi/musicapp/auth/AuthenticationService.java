package com.edi.musicapp.auth;

import com.edi.musicapp.auth.confirmationToken.ConfirmationToken;
import com.edi.musicapp.auth.confirmationToken.ConfirmationTokenService;
import com.edi.musicapp.config.JwtService;
import com.edi.musicapp.email.EmailSender;
import com.edi.musicapp.user.AppUser;
import com.edi.musicapp.user.Role;
import com.edi.musicapp.user.UserRepository;
import lombok.RequiredArgsConstructor;
import org.springframework.security.authentication.AuthenticationManager;
import org.springframework.security.authentication.DisabledException;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.userdetails.UsernameNotFoundException;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.UUID;

@Service
@RequiredArgsConstructor
public class AuthenticationService {

    private final EmailValidator emailValidator;
    private final UserRepository repository;
    private final PasswordEncoder passwordEncoder;
    private final JwtService jwtService;
    private final AuthenticationManager authenticationManager;
    private final ConfirmationTokenService confirmationTokenService;
    private final EmailSender emailSender;

    @Transactional
    public AuthenticationResponse register(RegisterRequest request) {
        boolean isValidEmail = emailValidator.test(request.getEmail());
        if (!isValidEmail){
            throw new IllegalStateException("Email not valid.");
        }

        var userExists = repository.findByEmail(request.getEmail()).isPresent();
        if (userExists) {
            throw new IllegalStateException("Email already taken.");
        }

        var user = AppUser.builder()
                .firstName(request.getFirstName())
                .lastName(request.getLastName())
                .email(request.getEmail())
                .password(passwordEncoder.encode(request.getPassword()))
                .role(Role.USER)
                .build();
        repository.save(user);
        //var jwtToken = jwtService.generateToken(user);
        String message = generateAndSendToken(user);
        return AuthenticationResponse.builder()
                .message(message)
                .build();
    }

    public AuthenticationResponse authenticate(AuthenticationRequest request) {
        try {
            authenticationManager.authenticate(
                    new UsernamePasswordAuthenticationToken(request.getEmail(), request.getPassword())
            );

            var user = repository.findByEmail(request.getEmail())
                    .orElseThrow(() -> new UsernameNotFoundException("User not found."));

            var jwtToken = jwtService.generateToken(user);
            return AuthenticationResponse.builder().token(jwtToken).build();

        } catch (DisabledException e) {
            var user = repository.findByEmail(request.getEmail()).orElseThrow();

            var lastToken = confirmationTokenService.getLastToken(user)
                    .orElseThrow(() -> new IllegalStateException("No token found"));

            if (lastToken.getExpiredAt().isBefore(LocalDateTime.now())) {
                generateAndSendToken(user);
                return AuthenticationResponse.builder()
                        .message("Account not confirmed and verification link expired. A new one has been sent to your email.")
                        .build();
            }

            return AuthenticationResponse.builder()
                    .message("Account not verified. Please check your email for the active link.")
                    .build();
        }
    }

    @Transactional
    public String confirmToken(String token) {
        ConfirmationToken confirmationToken = confirmationTokenService
                .getToken(token)
                .orElseThrow(() ->
                        new IllegalStateException("token not found"));

        if (confirmationToken.getConfirmedAt() != null) {
            throw new IllegalStateException("email already confirmed");
        }

        LocalDateTime expiredAt = confirmationToken.getExpiredAt();

        if (expiredAt.isBefore(LocalDateTime.now())) {
            throw new IllegalStateException("token expired");
        }

        confirmationTokenService.setConfirmedAt(token);
        repository.enableAppUser(confirmationToken.getAppUser().getEmail());

        return "confirmed";
    }

    public String resendVerificationToken(String email) {
        AppUser user = repository.findByEmail(email)
                .orElseThrow(() -> new IllegalStateException("User not found"));

        if (user.getEnabled()) {
            return "This account is already verified. Please log in.";
        }
        return generateAndSendToken(user);
    }

    private String generateAndSendToken(AppUser user) {
        String token = UUID.randomUUID().toString();

        ConfirmationToken confirmationToken = new ConfirmationToken(
                token,
                LocalDateTime.now(),
                LocalDateTime.now().plusMinutes(15),
                user
        );

        confirmationTokenService.saveConfirmationToken(confirmationToken);

        String link = "http://localhost:8080/api/v1/auth/confirm?token=" + token;

        emailSender.send(
                user.getEmail(),
                buildEmail(user.getFirstName(), link)
        );

        return "A confirmation link has been sent to your email.";
    }

    private String buildEmail(String name, String link) {
        return "<div style=\"font-family:Arial,sans-serif; max-width:600px; margin:auto; border:1px solid #eee; padding:20px;\">" +
                "<h2 style=\"color: #1DB954;\">Welcome to MusicApp, " + name + "!</h2>" +
                "<p>We're excited to have you. Before you start creating, please verify your email address.</p>" +
                "<div style=\"text-align: center; margin: 30px 0;\">" +
                "<a href=\"" + link + "\" style=\"background-color: #1DB954; color: white; padding: 15px 25px; text-decoration: none; border-radius: 5px; font-weight: bold;\">Verify Email Address</a>" +
                "</div>" +
                "<p>This link will expire in 15 minutes.</p>" +
                "<p>Happy generating,<br>The MusicApp Team</p>" +
                "</div>";
    }
}
