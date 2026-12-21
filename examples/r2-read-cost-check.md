# Check when extra reads change an R2 archive bill

Compare two 30-day workloads for the same fictional archive. Keep storage fixed and double the read requests and the data retrieved. Check which Cloudflare R2 storage class costs less in each case.

## Inputs

- The archive uses 1,010 GB-month of storage and has no new writes, listings, or other Class A operations in either period.
- In the first workload, 2 million Class B reads retrieve 280 GB in total. In the second, 4 million Class B reads retrieve 560 GB.
- Assume the Standard account's 10 GB-month storage and 10 million Class B monthly allowances are available for this archive. Infrequent Access has no free tier. All archive objects meet its 30-day minimum storage duration.
- Use the public pay-as-you-go rates. Each workload covers a full period on one rate, with amounts in USD before tax.

## Check the totals

Standard bills 1,000 GB-month after its storage allowance. Both workloads stay within its Class B allowance, and its retrieval rate is zero. Multiply 1,000 by $0.015 or by $0.0185, depending on the period.

Infrequent Access storage is 1,010 × $0.01 = $10.10. Add $0.90 per million reads and $0.01 for each GB retrieved.

| Workload | Standard at $0.015 | Standard at $0.0185 | Infrequent Access | Lower estimated cost |
| --- | ---: | ---: | ---: | --- |
| 2 million reads and 280 GB retrieved | $15.00 | $18.50 | $14.70 | Infrequent Access |
| 4 million reads and 560 GB retrieved | $15.00 | $18.50 | $19.30 | Standard |

For the first workload, the Infrequent Access total is $10.10 + $1.80 + $2.80. For the second, it is $10.10 + $3.60 + $5.60. Ask your agent to show each component and verify that it changes its answer after you double the reads.

As of December 21, 2026, Cloudflare schedules the higher Standard storage rate for pay-as-you-go subscriptions started or restarted on or after January 1, 2027, and for existing pay-as-you-go subscriptions from March 15, 2027. Contract pricing follows renewal. [R2 pricing](https://developers.cloudflare.com/r2/pricing/#r2-pricing) · [Cloudflare price change](https://developers.cloudflare.com/changelog/post/2026-12-08-r2-pricing-update/).

For a second check, swap the inputs for a different archive. Recalculate against the current rate and the allowances available to that workload. [Continue with Frugal’s cost check](https://github.com/fainir/frugal#try-one-cost-check).
