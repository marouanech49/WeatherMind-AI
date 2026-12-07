
package com.weathermind.repository;

import java.util.Optional;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.weathermind.entity.User;

@Repository
public interface UserRepository extends JpaRepository<User, Long> {

    // Rechercher un utilisateur par son email
    Optional<User> findByEmail(String email);

    // Rechercher un utilisateur par son nom
    Optional<User> findByUsername(String username);

    // Vérifier si un email existe déjà
    boolean existsByEmail(String email);

    // Vérifier si un nom d'utilisateur existe déjà
    boolean existsByUsername(String username);
}
