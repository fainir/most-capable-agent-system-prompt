# CLAUDE.md example for Java and Spring Boot (Spring Boot 4, Maven or Gradle)

Copy the block to `CLAUDE.md` in the root of your repository, or to `AGENTS.md` for Codex and others. Change the names, and delete what does not fit.

```markdown
# Shop

Orders and payments behind the web shop. Java 25, Spring Boot 4.2, PostgreSQL, Maven.

## Commands
- Start: `./mvnw spring-boot:run`, then http://localhost:8080
- One test: `./mvnw test -Dtest=OrderServiceTests#totalOfEmptyOrder`
- All tests: `./mvnw verify`
- Format: `./mvnw spotless:apply`

Use the wrapper `./mvnw`, not an installed `mvn`. Docker has to run for the database tests.

## Spring Boot 4, not 3
- `@MockitoBean` and `@MockitoSpyBean`. `@MockBean` and `@SpyBean` do not exist any more.
- `spring-boot-starter-webmvc`, not `spring-boot-starter-web`. Starters have a partner for tests, such as `spring-boot-starter-webmvc-test`.
- `@SpringBootTest` sets up no MockMvc. Add `@AutoConfigureMockMvc`.
- JSON is Jackson 3, imported from `tools.jackson`. Only the annotations are still in `com.fasterxml.jackson.annotation`.
- Requests to other services: `RestClient`. `RestTemplate` is deprecated.

## Code
- Dependencies come in through the constructor, into `final` fields. No `@Autowired` on fields.
- Controllers translate between HTTP and services, and return records. Never return a JPA entity.
- `@Transactional` belongs on public service methods that are called from another class.
- Settings are `@ConfigurationProperties` records, not single `@Value` fields.

## Tests
- Take the smallest one that does the job: plain JUnit for logic, `@WebMvcTest` for a controller, `@DataJpaTest` for a query, `@SpringBootTest` for a whole flow.
- Database tests use PostgreSQL in Testcontainers with `@ServiceConnection`, not H2.

## Careful
- Files in `src/main/resources/db/migration` that are on main are final. Add `V<next>__<what>.sql`.
- Ask before you add a dependency or change a public endpoint.
- Never log request bodies, tokens or email addresses.
```

## Why these lines

| Line | What happens without it |
|---|---|
| `@MockitoBean` | Years of tutorials use `@MockBean`. It was [removed in Spring Boot 4.0](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide), so the test does not compile |
| The names of the starters | `spring-boot-starter-web` still works, but it is [deprecated](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide), and test support now comes in a starter of its own |
| `tools.jackson` | An agent may add Jackson 2 as a second library. The settings you made for Jackson 3 do not apply to it |
| `RestClient` | Support for `RestTemplate` is [deprecated since Spring Boot 4.2](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.2-Release-Notes) |
| `@Transactional` and calls from another class | A method that calls another one in the same class [goes past the transaction](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html). Nothing warns you |
| Migrations are final | Flyway compares every migration that already ran with its file, and [stops when one was changed](https://documentation.red-gate.com/flyway/reference/configuration/flyway-namespace/flyway-validate-on-migrate-setting) |

## Lines for other setups

**Gradle**

```markdown
- Start: `./gradlew bootRun`
- One test: `./gradlew test --tests OrderServiceTests.totalOfEmptyOrder`
- All tests: `./gradlew check`
```

**Still on Spring Boot 3:** delete the section "Spring Boot 4, not 3". From 3.4 on, `@MockitoBean` works there too, so use it in new tests.

**Kotlin:** say so in the first lines, and write `data class` in place of records.

---

Checked on December 30, 2026 against the documentation of Spring Boot 4.2, Maven and Gradle. Other stacks and an empty template: [CLAUDE.md template](claude-md-template.md). Something is outdated? [Open an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new).
