# Voxel Christmas Cabin Nocturne (Pygame)

Une scène interactive de Noël en style voxel nocturne développée en **Python** avec **Pygame**, mettant en scène un chalet en rondins enneigé, un sapin scintillant, un feu de camp, un petit train, un chiot endormi, une tasse de chocolat chaud fumante, des aurores boréales et un moteur audio synthétisé sans fichier externe.

## Fonctionnalités

- **Chalet & ambiance cosy** : murs en rondins, toit enneigé, cheminée fumante, guirlandes commutables (`Classique`, `Pastel`, `Or chaleureux`) et fenêtres allumables/éteignables (`W`).
- **Aurores boréales & ciel nocturne** : bandes pastel animées (`B`), étoiles scintillantes, étoiles filantes (`O`) et traîneau du Père Noël (`T` ou clic dans le ciel).
- **Vie autour du feu** :
  - **Feu de camp** avec étincelles (`CampfireSpark`) ravivable au clic ou avec `F`.
  - **Chiot voxel endormi** (`SleepingPuppy`) avec respiration, bulles `z` et frétillement au clic ou avec `D`.
  - **Tasse de chocolat chaud** (`HotCocoaMug`) sur une souche avec vapeur animée (`CocoaSteam`), ravivable au clic ou avec `H`.
- **Lanternes suspendues (`HolidayLantern`)** : deux lanternes qui se balancent et s'illuminent au clic ou avec `V`.
- **Petit train de Noël (`ToyTrain`)** : locomotive et wagons circulant sur une voie enneigée au premier plan (`P`).
- **Audio synthétisé en Python (`ChristmasAudioEngine`)** : carillon de Noël et crépitement de feu générés en mémoire via `pygame.mixer.Sound` (sans NumPy ni assets externes), activables/coupables avec `M`.
- **Capture PNG instantanée** : sauvegarde de la scène en `christmas_cabin_capture.png` avec `K`.

## Prérequis

- Python 3.10+
- `pygame`

Installation :

```bash
pip install pygame