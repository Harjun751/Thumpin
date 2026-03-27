# Project Architecture

## Frameworks/Technologies
-  Front end **must** use Vue.
- Back end can use any appropriate framework - discuss and tell me which one.
- Use PostgreSQL if a database is required.

## Back end Structure
- Create an interface for connectors.
	- Each connector implementation should reside in it's own folder. So `connectors/youtube/...`, `connectors/plex/...`
	- This implementation of this interface specifies how the data is actually obtained from the source and fed to the ultimate consumer, the front-end.
- Use a logger and log events to both console and file.


## Connectors
- Use ytp-dlp for YouTube/soundcloud connectors

## Repository Structure
- The code shall be stored in a .git repository.
- It shall follow monorepo structure.

## Containerization
The whole application should be containerized using Docker. Maintain Dockerfiles for individual sections if necessary (front-end/back-end), and a compose yaml for orchestration.
