import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.util.UUID;

/** Récupère le CSV d'un rapport existant avec une clé lecteur ou contrôleur. */
class ExporterLot {
    public static void main(String[] args) throws Exception {
        if (args.length != 1) throw new IllegalArgumentException("Indiquer l’identifiant du lot.");
        var id = UUID.fromString(args[0]);
        var cle = System.getenv("CQ_CLE_API");
        if (cle == null || cle.isBlank()) throw new IllegalArgumentException("Définir CQ_CLE_API.");
        var base = System.getenv().getOrDefault("CQ_API_URL", "http://127.0.0.1:8012");
        var requete = HttpRequest.newBuilder(URI.create(base + "/v1/lots/" + id + "/export.csv"))
                .header("X-API-Key", cle).GET().build();
        var reponse = HttpClient.newHttpClient().send(requete, HttpResponse.BodyHandlers.ofByteArray());
        if (reponse.statusCode() != 200) throw new IllegalStateException("Erreur HTTP " + reponse.statusCode());
        var fichier = Path.of("lot-" + id + ".csv");
        Files.write(fichier, reponse.body(), StandardOpenOption.CREATE_NEW);
        System.out.println(fichier.toAbsolutePath());
    }
}
