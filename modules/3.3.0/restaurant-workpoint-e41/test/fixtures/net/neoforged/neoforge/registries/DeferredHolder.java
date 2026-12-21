package net.neoforged.neoforge.registries;public class DeferredHolder<R,T>{private final T value;public DeferredHolder(T t){value=t;}public T get(){return value;}}
