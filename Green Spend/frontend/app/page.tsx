import Link from 'next/link';

export default function Home() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center bg-background px-4 py-16">
      <div className="text-center mb-12 max-w-3xl">
        <h1 className="text-5xl md:text-6xl font-heading font-bold text-text-primary mb-6">
          GreenSpend AI
        </h1>
        <p className="text-xl md:text-2xl text-text-secondary mb-10 leading-relaxed">
          Upload Your Transactions to See Your Carbon Impact
        </p>
        <Link
          href="/upload"
          className="btn-primary text-lg px-10 py-4 inline-block"
        >
          Get Started
        </Link>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-5xl w-full mt-16">
        <div className="card-hover text-center">
          <div className="text-4xl mb-4">📊</div>
          <h3 className="text-lg font-heading font-bold text-text-primary mb-3">Upload Transactions</h3>
          <p className="text-text-secondary text-sm leading-relaxed">
            Upload your transaction CSV to analyze your spending patterns
          </p>
        </div>
        
        <div className="card-hover text-center">
          <div className="text-4xl mb-4">🌍</div>
          <h3 className="text-lg font-heading font-bold text-text-primary mb-3">Calculate Footprint</h3>
          <p className="text-text-secondary text-sm leading-relaxed">
            Get detailed carbon footprint analysis with category breakdowns
          </p>
        </div>
        
        <div className="card-hover text-center">
          <div className="text-4xl mb-4">✅</div>
          <h3 className="text-lg font-heading font-bold text-text-primary mb-3">Verify Badge</h3>
          <p className="text-text-secondary text-sm leading-relaxed">
            Earn and verify your Green Score Badge with blockchain simulation
          </p>
        </div>
      </div>
    </div>
  );
}

