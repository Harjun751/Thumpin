# User Stories

## Must-Have (MVP)

1. As a user, I want to be able to listen to a queue of music online with other users.
2. As a user, i want to search for a new song to add to the queue.
3. As a user, I want to add songs in search results to the queue.
4. As a user, I want to remove songs that I don't want from the queue
5. As a user, I want to re-order songs in the queue so that I can curate the play order.
6. As an admin without a large music library, I want the application to connect to the existing online libraries (youtube, soundcloud) so that my users can enjoy a wide selection of music by default.
7. As a user, I want to create a publicly-accessible room so that anyone can join me and listen.
8. As a user, I want to be able to join a public room using a room ID
9. As a user, I want to be able to pause the current song and have it pause for everyone.
10. As a user, I want to be able to resume the current song and have it resume for everyone.

## Nice-to-Have
1. As a user, I want to see the cover art of the currently-playing track, along with track metadata so that I can be informed of what's currently playing.
2. As a user expecting many guests, I want to turn on "user roles mode" so that I can manage access to the queue. (Admin - only 1. DJs - unlimited, free control with queue. Listener - no control but can vote?)
3. As a user, I want to be able to see the users in the room along with roles so that I know who I'm listening with
4. As an Admin wanting more tracks, I want to connect to plex/jellyfin/DLNA so that users can queue my local tracks.
5. As a user, I want to scan a QR code shown in the UI so that I can easily access and join the instance.
6. As a user, I want to be able to change the volume of the audio output on my device so that I can easily manage volume.
7. As a user, I want to create a private room with a password so that only my friends can join me.
8. As a user, I want to be able to join a private room using a room ID and a password.
9. As a user, I want to adjust volume output of Thumpin' so that I can set a comfortable level conveniently
10. As a user, I want to seek the track so that I can skip to the good part of the song together.
11. As a user, I want to be able to optionally set my name so that others know it's me

## Optional
1. As a user with a discerning eye for design, I want the site's background colour to update based on the currently-playing album art (e.g. plex ultrablur)
2. As a user who wants maximum convenience, I want to integrate as a discord app so that I don't have to open my browser to access it.
3. As a user, I want to see recommendations based on the current play queue so that I can play similar songs and keep the vibes going.
4. As an admin, I want the application to have a configurable cache of songs (via compose.yml), so that previously-played songs can be quickly played again.


## NFRS:
1. As a user, I want the next track to load less than or equal to a second so that gaps between playback aren't too long
	1. Note: It's okay for first track in queue to be longer. But other tracks queued should be pre-cached so that playback and going to the next song is quick.
2. As a user, I want reliability in tracks - tracks shouldn't skip or fail **silently**, so that I always know if my tracks are being played.

