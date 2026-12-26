import { useEffect, useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function FinancialRisk() {
  const [results, setResults] = useState(null);
  const [npaResults, setNpaResults] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchRiskData = async () => {
    try {
      setLoading(true);
      setError("");

      const [monteCarloResponse, npaResponse] = await Promise.all([
        fetch(`${API_BASE_URL}/simulation/monte-carlo`),
        fetch(`${API_BASE_URL}/simulation/npa-analysis`),
      ]);

      if (!monteCarloResponse.ok || !npaResponse.ok) {
        throw new Error("Unable to fetch financial risk data.");
      }

      const monteCarloData = await monteCarloResponse.json();
      const npaData = await npaResponse.json();

      setResults(monteCarloData.results);
      setNpaResults(npaData.results);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRiskData();
  }, []);

  const formatCurrency = (value) =>
    new Intl.NumberFormat("en-IN", {
      style: "currency",
      currency: "INR",
      maximumFractionDigits: 2,
    }).format(value);

  const monteCarloMetrics = results
    ? [
        {
          title: "Expected Loss",
          value: formatCurrency(results.expected_loss),
          description: "Average simulated portfolio loss",
          icon: "₹",
        },
        {
          title: "Median Loss",
          value: formatCurrency(results.median_loss),
          description: "Middle simulated loss",
          icon: "◈",
        },
        {
          title: "VaR 95%",
          value: formatCurrency(results.var_95),
          description: "95th percentile loss",
          icon: "◔",
        },
        {
          title: "VaR 99%",
          value: formatCurrency(results.var_99),
          description: "99th percentile loss",
          icon: "⚠",
        },
      ]
    : [];

  const npaMetrics = npaResults
    ? [
        {
          title: "Total Loans",
          value: npaResults.total_loans.toLocaleString("en-IN"),
          description: "Loans in synthetic portfolio",
        },
        {
          title: "NPA Loans",
          value: npaResults.npa_loans.toLocaleString("en-IN"),
          description: "Loans classified as NPA",
        },
        {
          title: "NPA Ratio",
          value: `${npaResults.npa_ratio}%`,
          description: "NPA loans / total loans",
        },
        {
          title: "Gross NPA Ratio",
          value: `${npaResults.gross_npa_ratio}%`,
          description: "NPA outstanding / total outstanding",
        },
      ]
    : [];

  return (
    <div className="min-h-screen bg-[#F7F5FC] text-[#211A2D]">
      <main className="p-6 md:p-8">
        {/* Page Heading */}
        <div className="mb-8 flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-sm font-medium text-purple-600">
              Financial Intelligence
            </p>

            <h1 className="mt-1 text-2xl font-bold md:text-3xl">
              Financial Risk Analysis
            </h1>

            <p className="mt-2 text-sm text-gray-500">
              Portfolio health, NPA analysis and Monte Carlo risk simulation.
            </p>
          </div>

          <button
            onClick={fetchRiskData}
            disabled={loading}
            className="rounded-xl bg-purple-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-purple-700 disabled:opacity-50"
          >
            {loading ? "Loading..." : "↻ Refresh Analysis"}
          </button>
        </div>

        {/* Loading */}
        {loading && (
          <div className="rounded-2xl border border-purple-100 bg-white p-10 text-center">
            <p className="font-medium text-purple-600">
              Analysing financial portfolio...
            </p>
          </div>
        )}

        {/* Error */}
        {!loading && error && (
          <div className="rounded-2xl border border-red-200 bg-red-50 p-6">
            <p className="font-semibold text-red-700">
              Unable to load financial risk data
            </p>
            <p className="mt-2 text-sm text-red-600">{error}</p>
          </div>
        )}

        {!loading && !error && results && npaResults && (
          <>
            {/* Monte Carlo Section */}
            <section>
              <div className="mb-4">
                <h2 className="text-lg font-bold">
                  Monte Carlo Risk Simulation
                </h2>
                <p className="mt-1 text-xs text-gray-400">
                  Financial loss estimates from 10,000 simulations.
                </p>
              </div>

              <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
                {monteCarloMetrics.map((metric) => (
                  <StatCard key={metric.title} {...metric} />
                ))}
              </div>
            </section>

            {/* NPA Section */}
            <section className="mt-10">
              <div className="mb-4">
                <h2 className="text-lg font-bold">
                  Non-Performing Asset Analysis
                </h2>
                <p className="mt-1 text-xs text-gray-400">
                  Loan portfolio classification and outstanding exposure.
                </p>
              </div>

              <div className="grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
                {npaMetrics.map((metric) => (
                  <StatCard key={metric.title} {...metric} />
                ))}
              </div>

              <div className="mt-6 grid gap-6 xl:grid-cols-2">
                <div className="rounded-2xl border border-purple-100 bg-white p-6 shadow-sm">
                  <h3 className="font-semibold">Loan Classification</h3>

                  <div className="mt-6 space-y-5">
                    <DetailRow
                      label="Standard Loans"
                      value={npaResults.standard_loans.toLocaleString("en-IN")}
                    />

                    <DetailRow
                      label="NPA Loans"
                      value={npaResults.npa_loans.toLocaleString("en-IN")}
                    />

                    <DetailRow
                      label="Total Outstanding"
                      value={formatCurrency(npaResults.total_outstanding)}
                    />

                    <DetailRow
                      label="NPA Outstanding"
                      value={formatCurrency(npaResults.npa_outstanding)}
                    />
                  </div>
                </div>

                <div className="rounded-2xl border border-purple-100 bg-white p-6 shadow-sm">
                  <h3 className="font-semibold">Portfolio Classification</h3>

                  <p className="mt-1 text-xs text-gray-400">
                    Distribution of standard and NPA loans.
                  </p>

                  <div className="mt-8">
                    <div className="mb-2 flex justify-between text-sm">
                      <span className="text-gray-500">Standard Loans</span>
                      <span className="font-semibold">
                        {npaResults.standard_loans}
                      </span>
                    </div>

                    <div className="h-4 overflow-hidden rounded-full bg-gray-100">
                      <div
                        className="h-full rounded-full bg-green-500"
                        style={{
                          width: `${
                            (npaResults.standard_loans /
                              npaResults.total_loans) *
                            100
                          }%`,
                        }}
                      />
                    </div>

                    <div className="mb-2 mt-6 flex justify-between text-sm">
                      <span className="text-gray-500">NPA Loans</span>
                      <span className="font-semibold">
                        {npaResults.npa_loans}
                      </span>
                    </div>

                    <div className="h-4 overflow-hidden rounded-full bg-gray-100">
                      <div
                        className="h-full rounded-full bg-red-500"
                        style={{
                          width: `${
                            (npaResults.npa_loans / npaResults.total_loans) *
                            100
                          }%`,
                        }}
                      />
                    </div>
                  </div>
                </div>
              </div>
            </section>

            {/* NPA Outstanding Distribution */}
            <section className="mt-10">
              <div className="mb-4">
                <h2 className="text-lg font-bold">
                  NPA Outstanding Distribution
                </h2>
                <p className="mt-1 text-xs text-gray-400">
                  Breakdown of outstanding financial exposure.
                </p>
              </div>

              <div className="rounded-2xl border border-purple-100 bg-white p-6 shadow-sm">
                <div className="mb-6">
                  <div className="mb-2 flex justify-between text-sm">
                    <span className="font-medium text-gray-600">
                      Standard Outstanding
                    </span>
                    <span className="font-semibold">
                      {npaResults.standard_outstanding_ratio}%
                    </span>
                  </div>

                  <div className="h-5 overflow-hidden rounded-full bg-gray-100">
                    <div
                      className="h-full rounded-full bg-green-500"
                      style={{
                        width: `${npaResults.standard_outstanding_ratio}%`,
                      }}
                    />
                  </div>
                </div>

                <div className="mb-8">
                  <div className="mb-2 flex justify-between text-sm">
                    <span className="font-medium text-gray-600">
                      NPA Outstanding
                    </span>
                    <span className="font-semibold">
                      {npaResults.gross_npa_ratio}%
                    </span>
                  </div>

                  <div className="h-5 overflow-hidden rounded-full bg-gray-100">
                    <div
                      className="h-full rounded-full bg-red-500"
                      style={{
                        width: `${npaResults.gross_npa_ratio}%`,
                      }}
                    />
                  </div>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  <div className="rounded-xl bg-green-50 p-4">
                    <p className="text-xs text-green-700">
                      Standard Outstanding
                    </p>
                    <p className="mt-2 text-lg font-bold text-green-800">
                      {formatCurrency(npaResults.standard_outstanding)}
                    </p>
                  </div>

                  <div className="rounded-xl bg-red-50 p-4">
                    <p className="text-xs text-red-700">NPA Outstanding</p>
                    <p className="mt-2 text-lg font-bold text-red-800">
                      {formatCurrency(npaResults.npa_outstanding)}
                    </p>
                  </div>
                </div>
              </div>
            </section>

            {/* Monte Carlo Loss Distribution */}
            <section className="mt-10">
              <div className="mb-4">
                <h2 className="text-lg font-bold">
                  Monte Carlo Loss Distribution
                </h2>
                <p className="mt-1 text-xs text-gray-400">
                  Frequency of portfolio losses across 10,000 simulations.
                </p>
              </div>

              <div className="rounded-2xl border border-purple-100 bg-white p-6 shadow-sm">
                <div className="mb-6 flex items-center justify-between">
                  <div>
                    <p className="text-sm font-semibold">
                      Simulated Loss Frequency
                    </p>
                    <p className="mt-1 text-xs text-gray-400">
                      Loss ranges in INR crores
                    </p>
                  </div>

                  <span className="rounded-lg bg-purple-50 px-3 py-2 text-xs font-semibold text-purple-600">
                    {results.number_of_simulations.toLocaleString("en-IN")} Runs
                  </span>
                </div>

                <div className="space-y-5">
                  {results.loss_distribution.map((item, index) => {
                    const maximumFrequency = Math.max(
                      ...results.loss_distribution.map(
                        (entry) => entry.frequency,
                      ),
                    );

                    const width =
                      maximumFrequency > 0
                        ? (item.frequency / maximumFrequency) * 100
                        : 0;

                    return (
                      <div key={index}>
                        <div className="mb-2 flex justify-between gap-3 text-xs">
                          <span className="font-medium text-gray-600">
                            {item.range}
                          </span>

                          <span className="font-semibold text-gray-800">
                            {item.frequency.toLocaleString("en-IN")}
                          </span>
                        </div>

                        <div className="h-3 overflow-hidden rounded-full bg-gray-100">
                          <div
                            className="h-full rounded-full bg-purple-500 transition-all duration-500"
                            style={{ width: `${width}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            </section>

            {/* Monte Carlo Details */}
            <section className="mt-10">
              <div className="mb-4">
                <h2 className="text-lg font-bold">Simulation Details</h2>
              </div>

              <div className="rounded-2xl border border-purple-100 bg-white p-6 shadow-sm">
                <div className="space-y-5">
                  <DetailRow
                    label="Number of Simulations"
                    value={results.number_of_simulations.toLocaleString(
                      "en-IN",
                    )}
                  />

                  <DetailRow
                    label="Theoretical Expected Loss"
                    value={formatCurrency(results.theoretical_expected_loss)}
                  />

                  <DetailRow
                    label="Maximum Simulated Loss"
                    value={formatCurrency(results.max_simulated_loss)}
                  />
                </div>
              </div>
            </section>

            {/* Research Disclaimer */}
            <div className="mt-8 rounded-xl border border-yellow-200 bg-yellow-50 p-4">
              <p className="text-sm font-semibold text-yellow-800">
                Research Prototype Notice
              </p>
              <p className="mt-1 text-xs leading-5 text-yellow-700">
                All results are generated using synthetic loan records and
                assumed PD and LGD values. They are illustrative simulation
                outputs, not actual banking risk estimates. The simplified NPA
                classification uses an overdue threshold of more than 90 days.
              </p>
            </div>
          </>
        )}
      </main>
    </div>
  );
}

function StatCard({ title, value, description, icon }) {
  return (
    <div className="rounded-2xl border border-purple-100 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:shadow-md">
      <div className="flex items-start justify-between">
        <p className="text-sm text-gray-500">{title}</p>

        <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-purple-50 font-bold text-purple-600">
          {icon || "◈"}
        </span>
      </div>

      <h3 className="mt-4 break-words text-xl font-bold text-[#211A2D]">
        {value}
      </h3>

      <p className="mt-2 text-xs text-gray-400">{description}</p>
    </div>
  );
}

function DetailRow({ label, value }) {
  return (
    <div className="flex flex-wrap justify-between gap-3 border-b border-gray-100 pb-3">
      <span className="text-sm text-gray-500">{label}</span>
      <span className="text-sm font-semibold">{value}</span>
    </div>
  );
}

export default FinancialRisk;
