# Purchase Application

An event-driven purchase application built with Python, FastAPI, Apache Kafka, and MongoDB.

## Architecture

- **Web Server:** Serves the web interface and publishes purchase events to Kafka.
- **Consumer:** Processes Kafka events and stores purchases in MongoDB.
- **Backend API:** Retrieves purchase records from MongoDB.
- **Docker:** Packages application services using non-root containers.

## CI/CD

GitHub Actions performs code validation, security scanning, Docker image builds, and image publishing to Amazon ECR.

Application releases are promoted through the GitOps repository.

## Related Repositories

- [Infrastructure](https://github.com/nitzanam12/purchase-infrastructure)
- [GitOps](https://github.com/nitzanam12/purchase-gitops)