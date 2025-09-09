# montecarlosim
Monte Carlo Simulation

This simulator uses a combination of established financial models to forecast FX risk. The core methodology involves three key mathematical concepts.
1. FX Path Simulation (Geometric Brownian Motion):
2. Correlated Asset Movements (Cholesky Decomposition)
3. Hedging Calculations (Interest Rate Parity)

**1. FX Path Simulation (Geometric Brownian Motion)**

Future exchange rate paths are simulated using _Geometric Brownian Motion_. This model assumes that the rate follows a "random walk" with a specific trend (drift) and level of uncertainty (volatility). For each monthly step, the next spot rate is calculated based on the current one.

The formula for a single step is:
$$S_{t} = S_{t-1} \cdot \exp\left( \left(\mu - \frac{1}{2}\sigma^2\right)\Delta t + \sigma\sqrt{\Delta t}Z \right)$$

* $\mu$ is the annual drift (expected trend).
* $\sigma$ is the annual volatility (magnitude of randomness).
* $Z$ is a random shock from a standard normal distribution.
* The term `- 0.5 * σ²` is a necessary mathematical adjustment (Ito's correction) to ensure the model's average behavior is accurate.

**2. Correlated Asset Movements (Cholesky Decomposition)**

To realistically model that EUR and INR rates don't move in isolation, their random shocks ($Z$) are correlated. The simulation achieves this using _Cholesky Decomposition_. 

This technique takes two independent random number streams and "mixes" them according to a specified correlation coefficient, `ρ`. It finds a matrix `L` such that when it's multiplied with the independent random numbers, the resulting random shocks have the desired correlation. This ensures that the simulated paths for EURUSD and INRUSD influence each other realistically.

**3. Hedging Calculations (Interest Rate Parity)**

The model calculates forward exchange rates for hedging purposes using the principle of _Interest Rate Parity_. This is a "no-arbitrage" or "no free lunch" concept stating that the forward exchange rate between two currencies should be the rate that makes an investor indifferent between two choices:

1.  Investing in the domestic currency (USD) at the domestic interest rate.
2.  Converting to a foreign currency (EUR or INR), investing at the foreign interest rate, and converting back to USD at a pre-agreed forward rate.

The formula calculates the exact forward rate `F` that equalizes these two outcomes:
$$F = S_0 \cdot \frac{1 + r_{domestic} \cdot T}{1 + r_{foreign} \cdot T}$$

* $S_0$ is the current spot exchange rate.
* $r_{domestic}$ and $r_{foreign}$ are the respective annual interest rates.
* $T$ is the time to maturity in years.
