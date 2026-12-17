// Artoria (ATL) - Copyright (c) 2026 ArtoriaLabs
// SPDX-License-Identifier: MIT

using System;
using System.Diagnostics;
using System.Runtime.CompilerServices;

interface ITransform
{
    long Apply(long tick);
}

abstract class Node : ITransform
{
    public readonly long Id;
    public long State;

    protected Node(long id)
    {
        Id = id;
    }

    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    public long Direct(long tick) => Id + tick;

    public abstract long Apply(long tick);

    public virtual void Notify(long tick)
    {
        State += tick;
    }
}

sealed class Add(long id) : Node(id)
{
    public override long Apply(long tick) => Id + tick;

    public override void Notify(long tick)
    {
        base.Notify(tick);
        State += Id;
    }
}

sealed class Flip(long id) : Node(id)
{
    public override long Apply(long tick) => Id ^ tick;

    public override void Notify(long tick)
    {
        base.Notify(tick);
        State ^= Id;
    }
}

static class Program
{
    private const int Count = 1024;

    [MethodImpl(MethodImplOptions.AggressiveInlining)]
    private static long ThroughInterface(ITransform item, long tick) => item.Apply(tick);

    private static void Populate(Node[] nodes, long seed)
    {
        for (int index = 0; index < nodes.Length; ++index)
        {
            long id = (index * 73L + seed) & 1023;
            nodes[index] = id < 512 ? new Add(id) : new Flip(id);
        }
    }

    private readonly struct Sample
    {
        private readonly long start;
        private readonly long bytes;

        public Sample()
        {
            bytes = GC.GetAllocatedBytesForCurrentThread();
            start = Stopwatch.GetTimestamp();
        }

        public void Report(string label, long operations, long sum, bool publish)
        {
            long end = Stopwatch.GetTimestamp();
            long allocated = GC.GetAllocatedBytesForCurrentThread() - bytes;
            if (publish)
            {
                long ns = (long)((end - start) * (1e9 / Stopwatch.Frequency));
                Console.WriteLine($"nodes.{label}\t{operations}\t{sum}\t{ns}\t{allocated}");
            }
        }
    }

    private static void Run(int rounds, int builds, bool publish)
    {
        var nodes = new Node[Count];
        Populate(nodes, 19);
        long operations = Count * rounds;
        long sum = 0;

        var sample = new Sample();
        for (long tick = 0; tick < rounds; ++tick)
        {
            foreach (Node node in nodes)
                sum += node.Direct(tick);
        }
        sample.Report("direct", operations, sum, publish);

        sum = 0;
        sample = new Sample();
        for (long tick = 0; tick < rounds; ++tick)
        {
            foreach (Node node in nodes)
                sum += node.Apply(tick);
        }
        sample.Report("virtual", operations, sum, publish);

        sum = 0;
        sample = new Sample();
        for (long tick = 0; tick < rounds; ++tick)
        {
            foreach (Node node in nodes)
                sum += ThroughInterface(node, tick);
        }
        sample.Report("interface", operations, sum, publish);

        sum = 0;
        sample = new Sample();
        for (long tick = 0; tick < rounds; ++tick)
        {
            foreach (Node node in nodes)
            {
                if (node is Add add)
                    sum += add.Id ^ tick;
            }
        }
        sample.Report("cast", operations, sum, publish);

        sum = 0;
        sample = new Sample();
        for (long tick = 0; tick < rounds; ++tick)
        {
            foreach (Node node in nodes)
            {
                node.Notify(tick);
                sum += node.State;
            }
        }
        sample.Report("traversal", operations, sum, publish);

        Array.Clear(nodes);
        sum = 0;
        sample = new Sample();
        for (long round = 0; round < builds; ++round)
        {
            Populate(nodes, round);
            foreach (Node node in nodes)
                sum += node.Apply(round);
            Array.Clear(nodes);
        }
        sample.Report("build", Count * builds, sum, publish);
    }

    public static void Main()
    {
        Run(8, 2, false);
        Run(4096, 256, true);
    }
}
