export default function Home() {
  return (
    <main className="flex min-h-screen flex-col items-center justify-center p-24">
      <h1 className="text-4xl font-bold">CCTV Forensic Platform</h1>
      <p className="mt-4 text-lg text-gray-600 dark:text-gray-400">
        AI-powered CCTV Forensic Investigation SaaS
      </p>
      <div className="mt-8 p-6 bg-gray-100 dark:bg-gray-800 rounded-lg">
        <h2 className="text-xl font-semibold">System Status</h2>
        <ul className="mt-4 space-y-2">
          <li>✓ Frontend: Running</li>
          <li>✓ API Gateway: Check at /api/health</li>
          <li>✓ Backend AI Service: Check at /api/v1/health</li>
        </ul>
      </div>
    </main>
  );
}
