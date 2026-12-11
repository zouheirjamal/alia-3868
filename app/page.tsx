import AliaViewer from '@/components/alia-viewer';

export default function Page() {
  return (
    <main>
      <AliaViewer
        style={{ height: '100dvh' }}
        // Example only: availability comes from the developer's own data.
        statuses={{ 'B-2': 'reserved', 'C-4': 'sold' }}
        subtitle="Tripoli · Lebanon · preliminary model"
        notes={[
          'Preliminary model: heights, stairs, facade fins and furniture are estimates until the architect\'s drawings arrive.',
          'The furnished interior is available in Block B, floors 1 to 4.',
          'Availability shown is sample data.',
        ]}
      />
    </main>
  );
}
