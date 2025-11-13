# Security Policy

## Supported Versions

We release patches for security vulnerabilities for the following versions:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |
| < 1.0   | :x:                |

## Reporting a Vulnerability

We take the security of the Agentic RAG System seriously. If you believe you have found a security vulnerability, please report it to us as described below.

### Please Do Not

- **Do not** open a public GitHub issue for security vulnerabilities
- **Do not** publicly disclose the vulnerability before it has been addressed

### Please Do

1. **Email** security concerns to the project maintainers (or use GitHub Security Advisories)
2. **Include** the following information:
   - Type of vulnerability (e.g., SQL injection, XSS, unauthorized access)
   - Full paths of source file(s) related to the vulnerability
   - Location of the affected source code (tag/branch/commit or direct URL)
   - Step-by-step instructions to reproduce the issue
   - Proof-of-concept or exploit code (if possible)
   - Impact of the issue, including how an attacker might exploit it

### What to Expect

- **Acknowledgment**: Within 48 hours of your report
- **Updates**: Regular updates on our progress
- **Timeline**: We aim to patch critical vulnerabilities within 7-14 days
- **Credit**: With your permission, we'll acknowledge your contribution in the security advisory

## Security Best Practices

### Deployment Security

#### 1. Environment Variables

**Never commit sensitive data**:
```bash
# Bad - hardcoded credentials
POSTGRES_PASSWORD=mysecretpassword

# Good - use strong, unique passwords
POSTGRES_PASSWORD=$(openssl rand -base64 32)
```

**Use env.template**:
- Copy `env.template` to `.env`
- Update with secure, random values
- Never commit `.env` files

#### 2. Database Security

**Change default credentials**:
```bash
# Generate strong passwords
POSTGRES_PASSWORD=$(openssl rand -base64 32)
```

**Network isolation**:
- Use Docker networks to isolate services
- Don't expose PostgreSQL port (5432) publicly
- Only backend should access the database

**Connection security**:
- Use SSL/TLS for PostgreSQL connections in production
- Configure `sslmode=require` in DATABASE_URL

#### 3. API Security

**Authentication** (Production):
- Implement API key authentication
- Use JWT tokens for user sessions
- Rate limit API endpoints

**CORS Configuration**:
```python
# Don't use allow_origins=["*"] in production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],  # Specific origins
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

**Input Validation**:
- Validate all user inputs
- Use Pydantic models for request validation
- Sanitize inputs before processing

#### 4. Docker Security

**Don't run as root**:
```dockerfile
# Create non-root user
RUN adduser --disabled-password --gecos '' appuser
USER appuser
```

**Scan images for vulnerabilities**:
```bash
# Using Docker Scout or Trivy
docker scan rag_backend:latest
trivy image rag_backend:latest
```

**Keep base images updated**:
- Regularly update base images
- Monitor for security patches
- Use specific version tags, not `latest`

#### 5. Secrets Management

**Use secrets management tools** in production:
- Docker Secrets
- Kubernetes Secrets
- HashiCorp Vault
- AWS Secrets Manager
- Azure Key Vault

**Example with Docker Secrets**:
```yaml
# docker-compose.yml
services:
  backend:
    secrets:
      - postgres_password
      
secrets:
  postgres_password:
    external: true
```

#### 6. Network Security

**Use HTTPS/TLS**:
- Enable TLS for all external communications
- Use Let's Encrypt for free SSL certificates
- Redirect HTTP to HTTPS

**Firewall rules**:
- Only expose necessary ports
- Use UFW or iptables to restrict access
- Configure security groups in cloud environments

#### 7. Monitoring & Logging

**Log security events**:
- Failed authentication attempts
- Unusual query patterns
- Database connection failures
- API abuse attempts

**Don't log sensitive data**:
```python
# Bad
logger.info(f"User password: {password}")

# Good
logger.info(f"User authentication attempt for: {username}")
```

**Set up alerts**:
- Monitor for suspicious activity
- Alert on repeated failed logins
- Track unusual resource usage

### Known Security Considerations

#### 1. Local Development vs. Production

This project is designed for **demonstration and development**. For production use:

- [ ] Enable authentication on OpenWebUI
- [ ] Implement API key authentication
- [ ] Use strong, unique passwords for all services
- [ ] Enable SSL/TLS for all connections
- [ ] Set up proper firewall rules
- [ ] Implement rate limiting
- [ ] Add comprehensive logging and monitoring
- [ ] Regular security audits
- [ ] Keep all dependencies updated

#### 2. Default Configuration

**The default configuration is insecure**:
- `WEBUI_AUTH: "False"` - No authentication on OpenWebUI
- Default database passwords
- CORS allows all origins
- No rate limiting
- No API authentication

**Change these before deploying to production!**

#### 3. Data Privacy

**Document privacy**:
- Documents stored in the database are not encrypted
- Implement encryption at rest for sensitive documents
- Consider document access controls

**Conversation privacy**:
- Conversation history is stored in plain text
- Implement user-level isolation
- Add data retention policies

#### 4. LLM Security

**Prompt injection**:
- The system is vulnerable to prompt injection attacks
- Implement input sanitization
- Use prompt guards (e.g., NeMo Guardrails)
- Monitor for suspicious prompts

**Output validation**:
- Validate LLM outputs before returning
- Check for sensitive information leakage
- Implement content filtering

#### 5. Dependencies

**Regular updates**:
```bash
# Check for vulnerabilities
pip-audit

# Update dependencies
pip install --upgrade -r requirements.txt
```

**Automated scanning**:
- Use Dependabot for automated dependency updates
- Enable GitHub security alerts
- Run security scans in CI/CD

### Production Deployment Checklist

Before deploying to production:

- [ ] Change all default passwords
- [ ] Generate strong, random secrets
- [ ] Enable authentication on all services
- [ ] Configure CORS with specific origins
- [ ] Enable HTTPS/TLS
- [ ] Set up firewall rules
- [ ] Implement rate limiting
- [ ] Add API authentication
- [ ] Enable comprehensive logging
- [ ] Set up monitoring and alerts
- [ ] Configure automated backups
- [ ] Implement data retention policies
- [ ] Run security scanning tools
- [ ] Document security configurations
- [ ] Set up incident response plan
- [ ] Regular security audits
- [ ] Keep dependencies updated
- [ ] Use secrets management system
- [ ] Enable database connection encryption
- [ ] Implement input validation
- [ ] Add output sanitization

### Security Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [Docker Security Best Practices](https://docs.docker.com/engine/security/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [PostgreSQL Security](https://www.postgresql.org/docs/current/security.html)
- [LLM Security](https://llmsecurity.net/)

### Vulnerability Disclosure Timeline

1. **Day 0**: Vulnerability reported
2. **Day 1-2**: Initial assessment and acknowledgment
3. **Day 3-7**: Investigation and patch development
4. **Day 7-14**: Testing and validation
5. **Day 14**: Security patch release
6. **Day 14+**: Public disclosure (coordinated)

### Past Security Advisories

No security advisories have been published yet.

### Security Updates

Subscribe to:
- GitHub Security Advisories for this repository
- Watch releases for security patches
- Follow project announcements

---

**Last Updated**: November 2025

Thank you for helping keep the Agentic RAG System secure!

