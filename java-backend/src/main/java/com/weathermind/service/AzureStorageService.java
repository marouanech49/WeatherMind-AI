
package com.weathermind.service;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;

import com.azure.core.util.BinaryData;
import com.azure.storage.blob.BlobClient;
import com.azure.storage.blob.BlobContainerClient;
import com.azure.storage.blob.BlobServiceClient;

@Service
@ConditionalOnProperty(
    prefix = "azure.storage",
    name = "enabled",
    havingValue = "true"
)
public class AzureStorageService {

    private final BlobServiceClient blobServiceClient;
    private final String containerName;

    public AzureStorageService(
            BlobServiceClient blobServiceClient,
            @Value("${azure.storage.container-name:weathermind-files}") String containerName) {

        this.blobServiceClient = blobServiceClient;
        this.containerName = containerName;
    }

    // Récupérer ou créer le conteneur Azure
    private BlobContainerClient getContainerClient() {

        BlobContainerClient containerClient =
                blobServiceClient.getBlobContainerClient(containerName);

        containerClient.createIfNotExists();

        return containerClient;
    }

    // Envoyer un fichier depuis un tableau de bytes
    public String uploadFile(String fileName, byte[] content) {

        BlobClient blobClient = getContainerClient()
                .getBlobClient(fileName);

        blobClient.upload(BinaryData.fromBytes(content), true);

        return blobClient.getBlobUrl();
    }

    // Envoyer un fichier depuis le disque
    public String uploadFileFromPath(String fileName, Path filePath)
            throws IOException {

        BlobClient blobClient = getContainerClient()
                .getBlobClient(fileName);

        blobClient.uploadFromFile(filePath.toString(), true);

        return blobClient.getBlobUrl();
    }

    // Télécharger un fichier
    public byte[] downloadFile(String fileName) {

        BlobClient blobClient = getContainerClient()
                .getBlobClient(fileName);

        if (!blobClient.exists()) {
            throw new IllegalArgumentException(
                    "Fichier introuvable dans Azure : " + fileName);
        }

        return blobClient.downloadContent().toBytes();
    }

    // Supprimer un fichier
    public boolean deleteFile(String fileName) {

        BlobClient blobClient = getContainerClient()
                .getBlobClient(fileName);

        return blobClient.deleteIfExists();
    }

    // Vérifier si un fichier existe
    public boolean fileExists(String fileName) {

        BlobClient blobClient = getContainerClient()
                .getBlobClient(fileName);

        return blobClient.exists();
    }

    // Lister les fichiers du conteneur
    public List<String> listFiles() {

        List<String> files = new ArrayList<>();

        for (var blobItem : getContainerClient().listBlobs()) {
            files.add(blobItem.getName());
        }

        return files;
    }
}
